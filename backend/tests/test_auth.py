from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
import pytest
from fastapi import Depends
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.main import create_app
from app.models import User
from app.security import create_access_token

TEST_SECRET_KEY = "test-only-secret-key-for-auth-tests-123456"


def _add_auth_probe_routes(client: TestClient) -> None:
    """Attach protected test-only routes to exercise auth dependencies."""
    from app.auth.dependencies import get_current_user, require_admin

    def current_user_probe(user: User = Depends(get_current_user)) -> dict[str, str]:
        return {"email": user.email, "role": user.role.value}

    def admin_probe(user: User = Depends(require_admin)) -> dict[str, str]:
        return {"email": user.email, "role": user.role.value}

    client.app.add_api_route("/test/current-user", current_user_probe, methods=["GET"])
    client.app.add_api_route("/test/admin", admin_probe, methods=["GET"])


def _register(client: TestClient, email: str = "ada@example.com") -> dict:
    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": "correct-horse-72"},
    )
    assert response.status_code == 201
    return response.json()


def test_register_hashes_password_and_returns_public_user(client, db_session: Session):
    response = client.post(
        "/api/auth/register",
        json={"email": "Ada@example.com", "password": "correct-horse-72"},
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "email": "ada@example.com",
        "role": "user",
    }
    stored_user = db_session.scalar(select(User).where(User.email == "ada@example.com"))
    assert stored_user is not None
    assert stored_user.password_hash != "correct-horse-72"
    assert bcrypt.checkpw(
        b"correct-horse-72", stored_user.password_hash.encode("utf-8")
    )


def test_register_rejects_duplicate_email_case_insensitively(client):
    _register(client, "ada@example.com")

    response = client.post(
        "/api/auth/register",
        json={"email": "ADA@example.com", "password": "correct-horse-72"},
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "not-an-email", "password": "correct-horse-72"},
        {"email": "ada@example.com", "password": "short"},
    ],
)
def test_register_rejects_invalid_email_or_weak_password(client, payload):
    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 422


def test_register_rejects_role_self_assignment(client):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "ada@example.com",
            "password": "correct-horse-72",
            "role": "admin",
        },
    )

    assert response.status_code == 422


def test_login_returns_jwt_and_token_authenticates_current_user(client):
    _register(client)
    _add_auth_probe_routes(client)

    response = client.post(
        "/api/auth/login",
        json={"email": "ada@example.com", "password": "correct-horse-72"},
    )
    assert response.status_code == 200
    token_response = response.json()
    assert token_response["token_type"] == "bearer"
    assert token_response["access_token"]

    protected_response = client.get(
        "/test/current-user",
        headers={"Authorization": f"Bearer {token_response['access_token']}"},
    )
    assert protected_response.status_code == 200
    assert protected_response.json() == {"email": "ada@example.com", "role": "user"}


def test_login_rejects_wrong_password(client):
    _register(client)

    response = client.post(
        "/api/auth/login",
        json={"email": "ada@example.com", "password": "wrong-password"},
    )

    assert response.status_code == 401


def test_protected_route_rejects_missing_bearer_token(client):
    _register(client)
    _add_auth_probe_routes(client)

    response = client.get("/test/current-user")

    assert response.status_code == 401


def test_protected_route_rejects_token_for_deleted_or_unknown_user(client):
    _add_auth_probe_routes(client)
    token = create_access_token(999999, TEST_SECRET_KEY)

    response = client.get(
        "/test/current-user", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired bearer token"


@pytest.mark.parametrize("role", ["user", "admin"])
def test_current_user_endpoint_returns_database_identity_and_role(
    client, user_factory, role
):
    from app.models import UserRole

    user = user_factory(role=UserRole(role))
    token = create_access_token(user.id, TEST_SECRET_KEY)

    response = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json() == {"id": user.id, "email": user.email, "role": role}


def test_current_user_endpoint_requires_authentication(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


@pytest.mark.parametrize("token_kind", ["expired", "garbage"])
def test_protected_route_rejects_expired_or_garbage_token(client, token_kind):
    _register(client)
    _add_auth_probe_routes(client)
    if token_kind == "expired":
        token = jwt.encode(
            {"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
            TEST_SECRET_KEY,
            algorithm="HS256",
        )
    else:
        token = "not.a.valid.jwt"

    response = client.get(
        "/test/current-user", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401


def test_non_admin_cannot_access_admin_route(client):
    _register(client)
    _add_auth_probe_routes(client)
    token_response = client.post(
        "/api/auth/login",
        json={"email": "ada@example.com", "password": "correct-horse-72"},
    ).json()

    response = client.get(
        "/test/admin",
        headers={"Authorization": f"Bearer {token_response['access_token']}"},
    )

    assert response.status_code == 403


def test_admin_email_allowlist_assigns_admin_role(test_database_url, db_session):
    admin_app = create_app(
        Settings(
            database_url=test_database_url,
            secret_key=TEST_SECRET_KEY,
            admin_emails="events-admin@example.com",
        )
    )
    with TestClient(admin_app) as admin_client:
        response = admin_client.post(
            "/api/auth/register",
            json={
                "email": "events-admin@example.com",
                "password": "correct-horse-72",
            },
        )
    admin_app.state.engine.dispose()

    assert response.status_code == 201
    assert response.json()["role"] == "admin"
