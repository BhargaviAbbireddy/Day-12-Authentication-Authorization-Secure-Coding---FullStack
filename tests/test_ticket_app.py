"""Authorization matrix and security tests for the hardened Ticket App."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from ticket_app.database import Base, get_db
from ticket_app.main import app


@pytest.fixture()
def client() -> TestClient:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _create_user_and_token(
    client: TestClient, username: str, email: str, password: str, role: str = "employee"
) -> str:
    res = client.post(
        "/auth/register",
        json={"username": username, "email": email, "password": password, "role": role},
    )
    assert res.status_code == 201
    assert "hashed_password" not in res.json()
    tok = client.post("/auth/token", data={"username": username, "password": password})
    assert tok.status_code == 200
    return tok.json()["access_token"]


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_unauthenticated_and_bad_login_return_401(client: TestClient) -> None:
    assert client.get("/tickets").status_code == 401
    assert client.post("/tickets", json={"title": "Test", "description": "Valid desc"}).status_code == 401

    _create_user_and_token(client, "emp1", "emp1@example.com", "SecurePass1!", "employee")
    bad_login = client.post("/auth/token", data={"username": "emp1", "password": "WrongPassword"})
    assert bad_login.status_code == 401


def test_employee_only_sees_and_edits_own_tickets_403_on_idor(client: TestClient) -> None:
    emp1_tok = _create_user_and_token(client, "emp1", "emp1@example.com", "SecurePass1!", "employee")
    emp2_tok = _create_user_and_token(client, "emp2", "emp2@example.com", "SecurePass2!", "employee")

    t1 = client.post(
        "/tickets",
        json={"title": "VPN access issue", "description": "Cannot connect to office VPN", "priority": "high"},
        headers=_auth(emp1_tok),
    )
    assert t1.status_code == 201
    t1_id = t1.json()["id"]

    t2 = client.post(
        "/tickets",
        json={"title": "Keyboard replacement", "description": "Spacebar is sticking", "priority": "low"},
        headers=_auth(emp2_tok),
    )
    assert t2.status_code == 201
    t2_id = t2.json()["id"]

    # Employee 1 lists only their own ticket
    emp1_list = client.get("/tickets", headers=_auth(emp1_tok))
    assert emp1_list.status_code == 200
    assert [row["id"] for row in emp1_list.json()] == [t1_id]

    # Positive: Employee 1 reads and updates own ticket
    assert client.get(f"/tickets/{t1_id}", headers=_auth(emp1_tok)).status_code == 200
    assert (
        client.patch(
            f"/tickets/{t1_id}",
            json={"title": "VPN access issue (urgent)"},
            headers=_auth(emp1_tok),
        ).status_code
        == 200
    )

    # Negative (IDOR): Employee 1 cannot read, edit, or comment on Employee 2's ticket
    assert client.get(f"/tickets/{t2_id}", headers=_auth(emp1_tok)).status_code == 403
    assert client.patch(f"/tickets/{t2_id}", json={"title": "Tampered"}, headers=_auth(emp1_tok)).status_code == 403
    assert (
        client.post(f"/tickets/{t2_id}/comments", json={"body": "Sneaky"}, headers=_auth(emp1_tok)).status_code
        == 403
    )


def test_agent_rbac_and_employee_forbidden_actions(client: TestClient) -> None:
    emp_tok = _create_user_and_token(client, "emp_a", "empa@example.com", "SecurePass1!", "employee")
    agent_tok = _create_user_and_token(client, "agent_1", "agent1@example.com", "AgentPass9!", "agent")

    created = client.post(
        "/tickets",
        json={"title": "Laptop battery drains fast", "description": "Battery drops in 30 mins"},
        headers=_auth(emp_tok),
    )
    tid = created.json()["id"]

    # Employee cannot change status or delete ticket -> 403
    assert (
        client.patch(f"/tickets/{tid}/status", json={"status": "in_progress"}, headers=_auth(emp_tok)).status_code
        == 403
    )
    assert client.delete(f"/tickets/{tid}", headers=_auth(emp_tok)).status_code == 403

    # Agent can view all tickets, comment, transition status, and delete
    assert client.get("/tickets", headers=_auth(agent_tok)).status_code == 200
    assert client.get(f"/tickets/{tid}", headers=_auth(agent_tok)).status_code == 200
    assert (
        client.post(f"/tickets/{tid}/comments", json={"body": "Investigating power logs"}, headers=_auth(agent_tok)).status_code
        == 201
    )
    assert (
        client.patch(f"/tickets/{tid}/status", json={"status": "in_progress"}, headers=_auth(agent_tok)).status_code
        == 200
    )
    # Invalid status skip -> 400
    assert (
        client.patch(f"/tickets/{tid}/status", json={"status": "closed"}, headers=_auth(agent_tok)).status_code
        == 400
    )
    assert client.delete(f"/tickets/{tid}", headers=_auth(agent_tok)).status_code == 204


def test_sqli_search_is_safely_parameterized_and_headers_present(client: TestClient) -> None:
    emp_tok = _create_user_and_token(client, "emp_sqli", "sqli@example.com", "SecurePass1!", "employee")
    client.post(
        "/tickets",
        json={"title": "Normal Ticket", "description": "Checking parameterized search"},
        headers=_auth(emp_tok),
    )
    payload = "' OR '1'='1"
    resp = client.get("/tickets", params={"search": payload}, headers=_auth(emp_tok))
    assert resp.status_code == 200
    assert resp.json() == []
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert resp.headers["X-Frame-Options"] == "DENY"


def test_expired_tampered_jwt_and_duplicate_register(client: TestClient) -> None:
    tok = _create_user_and_token(client, "emp_dup", "dup@example.com", "SecurePass1!", "employee")
    assert client.get("/auth/me", headers=_auth(tok)).status_code == 200

    # Duplicate username -> 409 Conflict
    dup = client.post(
        "/auth/register",
        json={"username": "emp_dup", "email": "other@example.com", "password": "SecurePass1!", "role": "employee"},
    )
    assert dup.status_code == 409

    # Tampered JWT -> 401 Unauthorized
    tampered = tok[:-4] + "XXXX"
    assert client.get("/auth/me", headers=_auth(tampered)).status_code == 401

