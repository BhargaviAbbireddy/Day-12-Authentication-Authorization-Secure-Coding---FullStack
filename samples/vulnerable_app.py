"""Intentionally vulnerable sample used for Day 12 OWASP Top 10 & AI-code SAST triage."""

import hashlib
import os
import sqlite3
from fastapi import FastAPI, UploadFile

app = FastAPI(debug=True)  # OWASP A02:2025 Security Misconfiguration (debug mode)
JWT_SECRET = "hardcoded-dev-secret-123"  # OWASP A02 / A04: Hardcoded signing secret
UPLOAD_DIR = "/tmp/uploads"


def weak_hash(password: str) -> str:
    # OWASP A04:2025 Cryptographic Failures (MD5 without salt)
    return hashlib.md5(password.encode()).hexdigest()


@app.get("/tickets/{ticket_id}")
def get_ticket_idor(ticket_id: int) -> dict[str, object]:
    # OWASP A01:2025 Broken Access Control (no auth, no owner/role check)
    conn = sqlite3.connect("tickets.db")
    row = conn.execute(f"SELECT id, title, owner FROM tickets WHERE id = {ticket_id}").fetchone()
    return {"ticket": row}


@app.get("/tickets/search")
def search_tickets_sqli(q: str) -> dict[str, object]:
    # OWASP A05:2025 Injection (raw f-string SQL query)
    conn = sqlite3.connect("tickets.db")
    query = f"SELECT id, title FROM tickets WHERE title LIKE '%{q}%'"
    rows = conn.execute(query).fetchall()
    return {"results": rows}


@app.post("/ai-upload")
async def naive_ai_upload(file: UploadFile) -> dict[str, str]:
    # Typical AI-generated flaw: unsanitized filename allows path traversal
    target = os.path.join(UPLOAD_DIR, file.filename or "upload.bin")
    data = await file.read()
    with open(target, "wb") as handle:
        handle.write(data)
    return {"saved_to": target}
