"""Integration tests for users API."""

import uuid

import pytest
from httpx import AsyncClient


def _unique_id():
    return uuid.uuid4().hex[:8]


async def _create_user(client: AsyncClient, prefix: str) -> dict:
    """Create a user and return user info."""
    uid = _unique_id()
    email = f"{prefix}-{uid}@example.com"
    username = f"{prefix}-{uid}"
    password = "password123"

    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "username": username, "password": password},
    )
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    return response.json()


@pytest.mark.asyncio
async def test_get_user_profile(async_client: AsyncClient):
    """Test getting a user's public profile."""
    user = await _create_user(async_client, "profile")

    response = await async_client.get(f"/api/v1/users/{user['id']}")
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == user["username"]
    assert data["reputation"] == 0


@pytest.mark.asyncio
async def test_get_nonexistent_user(async_client: AsyncClient):
    """Test getting a non-existent user."""
    fake_id = "00000000-0000-0000-0000-000000000000"
    response = await async_client.get(f"/api/v1/users/{fake_id}")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_user_questions(async_client: AsyncClient):
    """Test getting a user's questions."""
    user = await _create_user(async_client, "qauthor")

    # Create some questions
    for i in range(3):
        await async_client.post(
            "/api/v1/questions",
            json={
                "title": f"User question {i+1} for testing here",
                "body": f"Question body {i+1} with enough content.",
                "tags": ["test"],
            },
        )

    response = await async_client.get(f"/api/v1/users/{user['id']}/questions")
    assert response.status_code == 200
    data = response.json()
    assert data["pagination"]["total"] == 3


@pytest.mark.asyncio
async def test_get_user_answers(async_client: AsyncClient):
    """Test getting a user's answers."""
    # Create question author
    await _create_user(async_client, "qowner")

    # Create a question
    q_response = await async_client.post(
        "/api/v1/questions",
        json={
            "title": "Question for answer listing test here",
            "body": "This question will receive answers.",
            "tags": ["test"],
        },
    )
    question_id = q_response.json()["id"]

    # Create answer author and answers
    answerer = await _create_user(async_client, "answerer")
    for i in range(2):
        await async_client.post(
            f"/api/v1/questions/{question_id}/answers",
            json={"body": f"Answer {i+1} with detailed content."},
        )

    response = await async_client.get(f"/api/v1/users/{answerer['id']}/answers")
    assert response.status_code == 200
    data = response.json()
    assert len(data["data"]) == 2


@pytest.mark.asyncio
async def test_get_user_reputation(async_client: AsyncClient):
    """Test getting a user's reputation log."""
    user = await _create_user(async_client, "repuser")

    response = await async_client.get(f"/api/v1/users/{user['id']}/reputation")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
