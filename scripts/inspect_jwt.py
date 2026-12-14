"""Helper script to register a user, issue a JWT via /token, and decode its header & claims."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import jwt
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tasks_auth import ALGORITHM, JWT_SECRET_KEY, TASKS, USERS, app

USERS.clear()
TASKS.clear()

client = TestClient(app)
client.post("/register", json={"username": "alice", "password": "StrongPassword123!", "role": "member"})
resp = client.post("/token", data={"username": "alice", "password": "StrongPassword123!"})
token = resp.json()["access_token"]

header = jwt.get_unverified_header(token)
claims = jwt.decode(token, JWT_SECRET_KEY, algorithms=[ALGORITHM])

print(f"POST /token -> {resp.status_code} bearer token issued (length={len(token)})")
print("Header :", json.dumps(header))
print("Payload:", json.dumps(claims))

# Verify 401 vs 403 checks
unauth = client.get("/tasks")
bob_reg = client.post("/register", json={"username": "bob", "password": "StrongPassword456!", "role": "member"})
bob_tok = client.post("/token", data={"username": "bob", "password": "StrongPassword456!"}).json()["access_token"]
t1 = client.post("/tasks", json={"title": "Enable MFA"}, headers={"Authorization": f"Bearer {token}"}).json()["id"]
forbid = client.patch(f"/tasks/{t1}", json={"done": True}, headers={"Authorization": f"Bearer {bob_tok}"})
admin_forbid = client.get("/admin/audit", headers={"Authorization": f"Bearer {token}"})

print(f"GET /tasks (no token)          -> {unauth.status_code} {unauth.json()['detail']}")
print(f"PATCH /tasks/{t1} (bob on alice) -> {forbid.status_code} {forbid.json()['detail']}")
print(f"GET /admin/audit (member role) -> {admin_forbid.status_code} {admin_forbid.json()['detail']}")
