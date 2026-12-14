# Project instructions (Day 12 – FS04 Authentication, Authorization & Secure Coding)

Stack: Python 3.14, FastAPI, SQLAlchemy 2.0, SQLite, PyJWT, bcrypt, pytest, Bandit, pip-audit.
Commands:
- Run tests: `.\.venv\Scripts\python.exe -m pytest -q --cov=ticket_app --cov=tasks_auth --cov-report=term-missing`
- Run SAST: `.\.venv\Scripts\python.exe -m bandit -r ticket_app tasks_auth`
- Run audit: `.\.venv\Scripts\python.exe -m pip_audit`

Security rules:
- Never hardcode production secrets, API keys, or JWT signing keys in source code; read from environment variables.
- Hash passwords with `bcrypt` (adaptive slow hash); never store plaintext passwords or use MD5/SHA-1/unsalted SHA-256.
- Enforce authentication (`401`) and authorization/RBAC (`403`) in FastAPI dependencies on every protected route.
- Use SQLAlchemy ORM or parameterized queries only; never interpolate user input into SQL strings.
- Never leak stack traces, internal paths, or `hashed_password` in HTTP responses.
- Review `git diff` and re-run tests + Bandit before committing.
