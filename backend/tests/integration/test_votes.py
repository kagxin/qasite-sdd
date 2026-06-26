"""Integration tests for votes API."""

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


async def _create_question(client: AsyncClient, prefix: str) -> str:
    await _create_user_and_login(client, prefix)
    resp = await client.post(
        "/api/v1/questions",
        json={"title": f"Question by {prefix} for vote testing", "body": "Question body for vote test.", "tags": ["test"]},
    )
    return resp.json()["id"]


async def _create_answer(client: AsyncClient, question_id: str, prefix: str) -> str:
    await _create_user_and_login(client, prefix)
    resp = await client.post(
        f"/api/v1/questions/{question_id}/answers",
        json={"body": f"Answer by {prefix} for vote testing."},
    )
    return resp.json()["id"]


@pytest.mark.asyncio
async def test_vote_on_answer(async_client: AsyncClient):
    """Test voting on an answer."""
    question_id = await _create_question(async_client, "qowner")
    answer_id = await _create_answer(async_client, question_id, "answerer")
    await _create_user_and_login(async_client, "voter")

    response = await async_client.post(
        "/api/v1/votes",
        json={"target_type": "answer", "target_id": answer_id, "direction": 1},
    )
    assert response.status_code == 201
    assert response.json()["vote_count"] == 1


@pytest.mark.asyncio
async def test_remove_vote(async_client: AsyncClient):
    """Test removing a vote."""
    question_id = await _create_question(async_client, "qowner")
    await _create_user_and_login(async_client, "voter")

    # Vote first
    await async_client.post(
        "/api/v1/votes",
        json={"target_type": "question", "target_id": question_id, "direction": 1},
    )

    # Remove vote
    response = await async_client.delete(f"/api/v1/votes/question/{question_id}")
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_change_vote_direction(async_client: AsyncClient):
    """Test changing vote direction."""
    question_id = await _create_question(async_client, "qowner")
    await _create_user_and_login(async_client, "voter")

    # Vote up
    resp1 = await async_client.post(
        "/api/v1/votes",
        json={"target_type": "question", "target_id": question_id, "direction": 1},
    )
    assert resp1.json()["vote_count"] == 1

    # Change to down
    resp2 = await async_client.post(
        "/api/v1/votes",
        json={"target_type": "question", "target_id": question_id, "direction": -1},
    )
    assert resp2.json()["vote_count"] == -1


@pytest.mark.asyncio
async def test_double_vote_same_direction(async_client: AsyncClient):
    """Test voting twice in the same direction (should fail)."""
    question_id = await _create_question(async_client, "qowner")
    await _create_user_and_login(async_client, "voter")

    await async_client.post(
        "/api/v1/votes",
        json={"target_type": "question", "target_id": question_id, "direction": 1},
    )

    response = await async_client.post(
        "/api/v1/votes",
        json={"target_type": "question", "target_id": question_id, "direction": 1},
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_remove_nonexistent_vote(async_client: AsyncClient):
    """Test removing a vote that doesn't exist."""
    question_id = await _create_question(async_client, "qowner")
    await _create_user_and_login(async_client, "voter")

    response = await async_client.delete(f"/api/v1/votes/question/{question_id}")
    assert response.status_code == 404
