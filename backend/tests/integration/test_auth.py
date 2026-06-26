"""Integration tests for authentication API."""

import uuid

import pytest
from httpx import AsyncClient


def _unique_id():
    """Generate a unique ID for test data."""
    return uuid.uuid4().hex[:8]


@pytest.mark.asyncio
async def test_register_success(async_client: AsyncClient):
    """Test successful user registration."""
    uid = _unique_id()
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "email": f"user-{uid}@example.com",
            "username": f"user-{uid}",
            "password": "securepassword123",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == f"user-{uid}@example.com"
    assert data["username"] == f"user-{uid}"
    assert data["reputation"] == 0
    assert "id" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(async_client: AsyncClient):
    """Test registration with duplicate email."""
    uid = _unique_id()
    email = f"dup-{uid}@example.com"

    # First registration
    await async_client.post(
        "/api/v1/auth/register",
        json={"email": email, "username": f"user1-{uid}", "password": "password123"},
    )

    # Second registration with same email
    response = await async_client.post(
        "/api/v1/auth/register",
        json={"email": email, "username": f"user2-{uid}", "password": "password456"},
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_duplicate_username(async_client: AsyncClient):
    """Test registration with duplicate username."""
    uid = _unique_id()
    username = f"sameuser-{uid}"

    # First registration
    await async_client.post(
        "/api/v1/auth/register",
        json={"email": f"a-{uid}@example.com", "username": username, "password": "password123"},
    )

    # Second registration with same username
    response = await async_client.post(
        "/api/v1/auth/register",
        json={"email": f"b-{uid}@example.com", "username": username, "password": "password456"},
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_login_success(async_client: AsyncClient):
    """Test successful login."""
    uid = _unique_id()
    email = f"login-{uid}@example.com"
    password = "mypassword123"

    # Register user
    await async_client.post(
        "/api/v1/auth/register",
        json={"email": email, "username": f"login-{uid}", "password": password},
    )

    # Login
    response = await async_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == email


@pytest.mark.asyncio
async def test_login_wrong_password(async_client: AsyncClient):
    """Test login with wrong password."""
    uid = _unique_id()
    email = f"wrongpwd-{uid}@example.com"

    # Register user
    await async_client.post(
        "/api/v1/auth/register",
        json={"email": email, "username": f"wrongpwd-{uid}", "password": "correctpassword"},
    )

    # Login with wrong password
    response = await async_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "wrongpassword"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(async_client: AsyncClient):
    """Test login with non-existent user."""
    uid = _unique_id()
    response = await async_client.post(
        "/api/v1/auth/login",
        json={"email": f"nonexist-{uid}@example.com", "password": "anypassword"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user(async_client: AsyncClient):
    """Test getting current user info when authenticated."""
    uid = _unique_id()
    email = f"me-{uid}@example.com"
    password = "mypassword123"

    # Register and login
    await async_client.post(
        "/api/v1/auth/register",
        json={"email": email, "username": f"me-{uid}", "password": password},
    )
    await async_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )

    # Get current user
    response = await async_client.get("/api/v1/auth/me")
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == email


@pytest.mark.asyncio
async def test_get_current_user_unauthorized(async_client: AsyncClient):
    """Test getting current user info when not authenticated."""
    response = await async_client.get("/api/v1/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_logout(async_client: AsyncClient):
    """Test logout."""
    uid = _unique_id()
    email = f"logout-{uid}@example.com"
    password = "mypassword123"

    # Register and login
    await async_client.post(
        "/api/v1/auth/register",
        json={"email": email, "username": f"logout-{uid}", "password": password},
    )
    await async_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )

    # Logout
    response = await async_client.post("/api/v1/auth/logout")
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_register_validation_short_password(async_client: AsyncClient):
    """Test registration with too short password."""
    uid = _unique_id()
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "email": f"short-{uid}@example.com",
            "username": f"short-{uid}",
            "password": "123",
        },
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_validation_invalid_email(async_client: AsyncClient):
    """Test registration with invalid email."""
    uid = _unique_id()
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "email": "notanemail",
            "username": f"invalid-{uid}",
            "password": "password123",
        },
    )
    assert response.status_code == 422
