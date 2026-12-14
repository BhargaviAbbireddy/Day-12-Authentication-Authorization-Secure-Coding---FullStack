"""Hardened FastAPI Ticket App with JWT Auth, RBAC, and OWASP Top 10 controls."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from ticket_app.config import settings
from ticket_app.database import Base, engine, get_db
from ticket_app.models import Ticket, TicketComment, TicketStatus, User, UserRole
from ticket_app.schemas import (
    CommentCreate,
    CommentOut,
    TicketCreate,
    TicketEmployeeUpdate,
    TicketOut,
    TicketStatusUpdate,
    TokenOut,
    UserOut,
    UserRegister,
)
from ticket_app.security import (
    create_access_token,
    get_current_user,
    hash_password,
    require_role,
    verify_password,
)

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    TicketStatus.OPEN.value: {TicketStatus.IN_PROGRESS.value},
    TicketStatus.IN_PROGRESS.value: {TicketStatus.RESOLVED.value},
    TicketStatus.RESOLVED.value: {TicketStatus.CLOSED.value},
    TicketStatus.CLOSED.value: set(),
}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.allowed_origins),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def add_security_headers(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(Exception)
async def safe_unhandled_exception(_request: Request, _exc: Exception) -> JSONResponse:
    # Never leak tracebacks or internal database details to clients (OWASP A02:2025).
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )


def _get_ticket_or_404(db: Session, ticket_id: int) -> Ticket:
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if ticket is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    return ticket


def _ensure_ticket_access(ticket: Ticket, current_user: User) -> None:
    if current_user.role == UserRole.AGENT.value:
        return
    if ticket.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this ticket",
        )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/auth/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(body: UserRegister, db: Annotated[Session, Depends(get_db)]) -> User:
    existing = (
        db.query(User)
        .filter((User.username == body.username) | (User.email == body.email))
        .first()
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already registered",
        )
    user = User(
        username=body.username,
        email=body.email,
        hashed_password=hash_password(body.password),
        role=body.role.value,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/token", response_model=TokenOut)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_db)],
) -> TokenOut:
    user = db.query(User).filter(User.username == form_data.username).first()
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenOut(access_token=create_access_token(user))


@app.get("/auth/me", response_model=UserOut)
def read_me(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    return current_user


@app.post("/tickets", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
def create_ticket(
    body: TicketCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Ticket:
    ticket = Ticket(
        title=body.title.strip(),
        description=body.description.strip(),
        category=body.category.strip(),
        priority=body.priority.value,
        owner_id=current_user.id,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@app.get("/tickets", response_model=list[TicketOut])
def list_tickets(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    search: Annotated[str | None, Query(max_length=80)] = None,
) -> list[Ticket]:
    query = db.query(Ticket)
    if current_user.role != UserRole.AGENT.value:
        query = query.filter(Ticket.owner_id == current_user.id)
    if search:
        # Parameterized ORM .contains() prevents SQL injection (OWASP A05:2025).
        query = query.filter(Ticket.title.contains(search.strip()))
    return query.order_by(Ticket.id.asc()).all()


@app.get("/tickets/{ticket_id}", response_model=TicketOut)
def get_ticket(
    ticket_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Ticket:
    ticket = _get_ticket_or_404(db, ticket_id)
    _ensure_ticket_access(ticket, current_user)
    return ticket


@app.patch("/tickets/{ticket_id}", response_model=TicketOut)
def update_own_ticket(
    ticket_id: int,
    body: TicketEmployeeUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Ticket:
    ticket = _get_ticket_or_404(db, ticket_id)
    if ticket.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the ticket owner can edit ticket content",
        )
    if body.title is not None:
        ticket.title = body.title.strip()
    if body.description is not None:
        ticket.description = body.description.strip()
    db.commit()
    db.refresh(ticket)
    return ticket


@app.patch("/tickets/{ticket_id}/status", response_model=TicketOut)
def update_ticket_status(
    ticket_id: int,
    body: TicketStatusUpdate,
    _agent: Annotated[User, Depends(require_role(UserRole.AGENT))],
    db: Annotated[Session, Depends(get_db)],
) -> Ticket:
    ticket = _get_ticket_or_404(db, ticket_id)
    if body.status.value not in ALLOWED_TRANSITIONS[ticket.status]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid transition from {ticket.status} to {body.status.value}",
        )
    ticket.status = body.status.value
    db.commit()
    db.refresh(ticket)
    return ticket


@app.post("/tickets/{ticket_id}/comments", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
def add_comment(
    ticket_id: int,
    body: CommentCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TicketComment:
    ticket = _get_ticket_or_404(db, ticket_id)
    _ensure_ticket_access(ticket, current_user)
    comment = TicketComment(
        ticket_id=ticket.id,
        author_id=current_user.id,
        body=body.body.strip(),
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@app.delete("/tickets/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(
    ticket_id: int,
    _agent: Annotated[User, Depends(require_role(UserRole.AGENT))],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    ticket = _get_ticket_or_404(db, ticket_id)
    db.delete(ticket)
    db.commit()
