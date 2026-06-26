"""Integration tests for answers API."""

import uuid

import pytest
from httpx import AsyncClient


def _unique_id():
    return uuid.uuid4().hex[:8]


async def _create_user_and_login(client: AsyncClient, prefix: str) -> dict:
    uid = _unique_id()
    email = f"{prefix}-{uid}@example.com"
    username = f"{prefix}-{uid}"
    await client.post("/api/v1/auth/register", json={"email": email, "username": username, "password": "password123"})
    resp = await client.post("/api/v1/auth/login", json={"email": email, "password": "password123"})
    return resp.json()


@pytest.mark.asyncio
async def test_list_answers(async_client: AsyncClient):
    """Test listing answers for a question."""
    await _create_user_and_login(async_client, "qowner")

    q_resp = await async_client.post(
        "/api/v1/questions",
        json={"title": "Question for answer list test here", "body": "Body content for the question.", "tags": ["test"]},
    )
    question_id = q_resp.json()["id"]

    await _create_user_and_login(async_client, "answerer")
    for i in range(3):
        await async_client.post(f"/api/v1/questions/{question_id}/answers", json={"body": f"Answer {i+1} content here."})

    response = await async_client.get(f"/api/v1/questions/{question_id}/answers")
    assert response.status_code == 200
    data = response.json()
    assert len(data["data"]) == 3


@pytest.mark.asyncio
async def test_create_answer_unauthorized(async_client: AsyncClient):
    """Test creating an answer without authentication."""
    await _create_user_and_login(async_client, "qowner")

    q_resp = await async_client.post(
        "/api/v1/questions",
        json={"title": "Unauthorized answer test question here", "body": "Body content for the question here.", "tags": ["test"]},
    )
    question_id = q_resp.json()["id"]

    # Create a new client without auth
    from httpx import ASGITransport, AsyncClient as AC
    from app.main import app

    transport = ASGITransport(app=app)
    async with AC(transport=transport, base_url="http://test") as no_auth_client:
        response = await no_auth_client.post(
            f"/api/v1/questions/{question_id}/answers",
            json={"body": "This should fail because not logged in at all."},
        )
        assert response.status_code == 401


@pytest.mark.asyncio
async def test_answer_on_nonexistent_question(async_client: AsyncClient):
    """Test creating an answer on a non-existent question."""
    await _create_user_and_login(async_client, "answerer")

    fake_id = "00000000-0000-0000-0000-000000000000"
    response = await async_client.post(
        f"/api/v1/questions/{fake_id}/answers",
        json={"body": "This should fail because question not found."},
    )
    assert response.status_code == 404
