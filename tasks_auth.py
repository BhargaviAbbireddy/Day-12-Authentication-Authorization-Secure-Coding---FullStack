"""Day 12 Video 1 Activity: /tasks API protected with JWT authentication and ownership checks."""

from __future__ import annotations

import os
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Annotated

import bcrypt
import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
# Ephemeral fallback is generated only for local/test runs when JWT_SECRET_KEY is unset.
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY") or secrets.token_urlsafe(32)

app = FastAPI(title="Tasks JWT API", version="1.0.0")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(default="member", pattern="^(member|admin)$")


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    done: bool = False


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    done: bool | None = None


class TaskOut(BaseModel):
    id: int
    title: str
    done: bool
    owner: str


USERS: dict[str, dict[str, str]] = {}
TASKS: dict[int, dict[str, object]] = {}
_NEXT_TASK_ID = 1


def hash_password(plain_password: str) -> str:
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


def create_access_token(subject: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)).timestamp()),
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> dict[str, str]:
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError as exc:
        raise credentials_exc from exc

    username = payload.get("sub")
    if not isinstance(username, str) or username not in USERS:
        raise credentials_exc
    user = USERS[username]
    return {"username": user["username"], "role": user["role"]}


def require_admin(current_user: Annotated[dict[str, str], Depends(get_current_user)]) -> dict[str, str]:
    if current_user["role"] != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    return current_user


@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(body: UserCreate) -> dict[str, str]:
    if body.username in USERS:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")
    USERS[body.username] = {
        "username": body.username,
        "hashed_password": hash_password(body.password),
        "role": body.role,
    }
    return {"username": body.username, "role": body.role}


@app.post("/token", response_model=TokenResponse)
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]) -> TokenResponse:
    user = USERS.get(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(subject=user["username"], role=user["role"])
    return TokenResponse(access_token=token)


@app.post("/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    body: TaskCreate,
    current_user: Annotated[dict[str, str], Depends(get_current_user)],
) -> TaskOut:
    global _NEXT_TASK_ID
    task = {
        "id": _NEXT_TASK_ID,
        "title": body.title.strip(),
        "done": body.done,
        "owner": current_user["username"],
    }
    TASKS[_NEXT_TASK_ID] = task
    _NEXT_TASK_ID += 1
    return TaskOut(**task)


@app.get("/tasks", response_model=list[TaskOut])
def list_tasks(current_user: Annotated[dict[str, str], Depends(get_current_user)]) -> list[TaskOut]:
    return [
        TaskOut(**task)
        for task in TASKS.values()
        if current_user["role"] == "admin" or task["owner"] == current_user["username"]
    ]


@app.patch("/tasks/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    body: TaskUpdate,
    current_user: Annotated[dict[str, str], Depends(get_current_user)],
) -> TaskOut:
    task = TASKS.get(task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if task["owner"] != current_user["username"] and current_user["role"] != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot edit another user's task")
    if body.title is not None:
        task["title"] = body.title.strip()
    if body.done is not None:
        task["done"] = body.done
    return TaskOut(**task)


@app.get("/admin/audit")
def admin_audit(admin_user: Annotated[dict[str, str], Depends(require_admin)]) -> dict[str, object]:
    return {"checked_by": admin_user["username"], "user_count": len(USERS), "task_count": len(TASKS)}
