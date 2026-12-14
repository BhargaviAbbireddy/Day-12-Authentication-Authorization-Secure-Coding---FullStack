# Day 12 – Authentication, Authorization & Secure Coding (FS04)

FastAPI security lab and verification suite covering JWT authentication, role-based access control (RBAC), OWASP Top 10 (2025) mitigations, Bandit SAST triage, and dependency auditing.

## Project Structure

- `ticket_app/` – Hardened Employee Support Ticket API (FastAPI + SQLAlchemy 2.0 + SQLite + PyJWT + bcrypt)
  - `config.py` – Environment-sourced configuration (`JWT_SECRET_KEY`, `DATABASE_URL`, `ALLOWED_ORIGINS`, `ACCESS_TOKEN_EXPIRE_MINUTES`)
  - `database.py` – SQLAlchemy 2.0 engine and session dependency
  - `models.py` – ORM models (`User`, `Ticket`, `TicketComment`) and enums (`UserRole`, `TicketStatus`, `TicketPriority`)
  - `schemas.py` – Pydantic input validation and safe output schemas (`UserOut` omits `hashed_password`)
  - `security.py` – bcrypt password hashing, JWT issuance/validation (`401`), and `require_role` RBAC dependency (`403`)
  - `main.py` – Auth routes, ticket/comment endpoints with IDOR/ownership checks, security headers middleware, CORS, and non-leaking 500 handler
- `tasks_auth.py` – JWT authentication & ownership activity (`/register`, `/token`, `/tasks`, `/admin/audit`)
- `samples/vulnerable_app.py` – Intentionally vulnerable sample used for pre-remediation Bandit SAST triage
- `tests/` – Pytest authorization matrix & security tests (`test_tasks_auth.py`, `test_ticket_app.py`)
- `scripts/` – Helper scripts (`inspect_jwt.py`, `capture_evidence.py`, `build_day12_docx.py`)
- `screenshots/` – Captured terminal evidence and figures
- `AGENTS.md` – Security coding rules and verification commands
- `requirements.txt` – Python dependencies

## Setup & Verification

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Run tests with coverage
.\.venv\Scripts\python.exe -m pytest -q --cov=ticket_app --cov=tasks_auth --cov-report=term-missing

# Run Bandit SAST scan
.\.venv\Scripts\python.exe -m bandit -r ticket_app tasks_auth.py

# Run dependency vulnerability audit
.\.venv\Scripts\python.exe -m pip_audit
```

## Author

- **Name:** bhargavi abbireddy
- **Email:** nbhargaviabbireddy@gmail.com

