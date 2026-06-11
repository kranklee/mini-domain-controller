import os

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = "test-secret-key"

import pytest
import anyio
from httpx import ASGITransport, AsyncClient

from app.core.database import Base, engine
from app.main import app


async def async_request(method: str, url: str, **kwargs):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as client:
        return await client.request(method, url, **kwargs)


def request(method: str, url: str, **kwargs):
    async def runner():
        return await async_request(method, url, **kwargs)

    return anyio.run(runner)


@pytest.fixture(autouse=True)
def reset_database() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_user_registration_works() -> None:
    response = request(
        "POST",
        "/api/v1/auth/register",
        json={
            "username": "admin",
            "email": "admin@example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "admin"
    assert data["role"] == "admin"
    assert "hashed_password" not in data


def test_login_returns_access_token() -> None:
    request(
        "POST",
        "/api/v1/auth/register",
        json={
            "username": "admin",
            "email": "admin@example.com",
            "password": "StrongPass123",
        },
    )

    response = request(
        "POST",
        "/api/v1/auth/login",
        data={"username": "admin", "password": "StrongPass123"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["token_type"] == "bearer"
    assert data["access_token"]


def test_wrong_password_increments_failed_attempts() -> None:
    request(
        "POST",
        "/api/v1/auth/register",
        json={
            "username": "admin",
            "email": "admin@example.com",
            "password": "StrongPass123",
        },
    )

    response = request(
        "POST",
        "/api/v1/auth/login",
        data={"username": "admin", "password": "WrongPass123"},
    )

    assert response.status_code == 401

    login_response = request(
        "POST",
        "/api/v1/auth/login",
        data={"username": "admin", "password": "StrongPass123"},
    )
    token = login_response.json()["access_token"]

    profile_response = request(
        "GET",
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert profile_response.json()["failed_login_attempts"] == 0


def test_locked_user_cannot_log_in_after_five_failed_attempts() -> None:
    request(
        "POST",
        "/api/v1/auth/register",
        json={
            "username": "admin",
            "email": "admin@example.com",
            "password": "StrongPass123",
        },
    )

    for _ in range(5):
        response = request(
            "POST",
            "/api/v1/auth/login",
            data={"username": "admin", "password": "WrongPass123"},
        )
        assert response.status_code == 401

    response = request(
        "POST",
        "/api/v1/auth/login",
        data={"username": "admin", "password": "StrongPass123"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Account is locked"
