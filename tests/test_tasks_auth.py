"""Tests for Day 12 Video 1 Activity: /tasks JWT auth, ownership 403, and role checks."""

from __future__ import annotations

import jwt
from fastapi.testclient import TestClient

from tasks_auth import ALGORITHM, JWT_SECRET_KEY, TASKS, USERS, app


def _reset_store() -> None:
    USERS.clear()
    TASKS.clear()


def _register_and_login(client: TestClient, username: str, password: str, role: str = "member") -> str:
    reg = client.post("/register", json={"username": username, "password": password, "role": role})
    assert reg.status_code == 201
    tok = client.post("/token", data={"username": username, "password": password})
    assert tok.status_code == 200
    return tok.json()["access_token"]


def test_unauthenticated_returns_401() -> None:
    _reset_store()
    client = TestClient(app)
    resp = client.get("/tasks")
    assert resp.status_code == 401


def test_jwt_claims_and_ownership_403() -> None:
    _reset_store()
    client = TestClient(app)
    alice_token = _register_and_login(client, "alice", "StrongPass123!", "member")
    bob_token = _register_and_login(client, "bob", "StrongPass456!", "member")

    claims = jwt.decode(alice_token, JWT_SECRET_KEY, algorithms=[ALGORITHM])
    assert claims["sub"] == "alice"
    assert claims["role"] == "member"
    assert {"iat", "exp", "jti"}.issubset(claims.keys())

    created = client.post(
        "/tasks",
        json={"title": "Rotate JWT signing key"},
        headers={"Authorization": f"Bearer {alice_token}"},
    )
    assert created.status_code == 201
    task_id = created.json()["id"]

    # Bob cannot edit Alice's task -> 403 Forbidden
    forbidden = client.patch(
        f"/tasks/{task_id}",
        json={"done": True},
        headers={"Authorization": f"Bearer {bob_token}"},
    )
    assert forbidden.status_code == 403


def test_role_check_admin_audit() -> None:
    _reset_store()
    client = TestClient(app)
    member_token = _register_and_login(client, "alice", "StrongPass123!", "member")
    admin_token = _register_and_login(client, "sec_admin", "AdminPass789!", "admin")

    assert client.get("/admin/audit", headers={"Authorization": f"Bearer {member_token}"}).status_code == 403
    ok = client.get("/admin/audit", headers={"Authorization": f"Bearer {admin_token}"})
    assert ok.status_code == 200
    assert ok.json()["checked_by"] == "sec_admin"
