"""Integration tests for questions API."""

import uuid

import pytest
from httpx import AsyncClient


def _unique_id():
    """Generate a unique ID for test data."""
    return uuid.uuid4().hex[:8]


async def _create_user_and_login(client: AsyncClient, prefix: str) -> dict:
    """Helper to register and login a user with unique email."""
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
async def test_create_question(async_client: AsyncClient):
    """Test creating a new question."""
    await _create_user_and_login(async_client, "asker")

    response = await async_client.post(
        "/api/v1/questions",
        json={
            "title": "How to use FastAPI with SQLAlchemy?",
            "body": "I want to know how to properly set up async SQLAlchemy with FastAPI.",
            "tags": ["python", "fastapi", "sqlalchemy"],
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "How to use FastAPI with SQLAlchemy?"
    assert len(data["tags"]) == 3
    assert data["vote_count"] == 0
    assert data["answer_count"] == 0


@pytest.mark.asyncio
async def test_create_question_unauthorized(async_client: AsyncClient):
    """Test creating a question without authentication."""
    response = await async_client.post(
        "/api/v1/questions",
        json={
            "title": "Unauthorized question",
            "body": "This should fail because I'm not logged in.",
            "tags": ["test"],
        },
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_questions(async_client: AsyncClient):
    """Test listing questions."""
    await _create_user_and_login(async_client, "lister")

    for i in range(3):
        await async_client.post(
            "/api/v1/questions",
            json={
                "title": f"Question {i+1}: Testing the API",
                "body": f"This is test question number {i+1} with enough content.",
                "tags": ["test"],
            },
        )

    # List questions
    response = await async_client.get("/api/v1/questions")
    assert response.status_code == 200
    data = response.json()
    assert len(data["data"]) == 3
    assert data["pagination"]["total"] == 3


@pytest.mark.asyncio
async def test_get_question_detail(async_client: AsyncClient):
    """Test getting question details."""
    await _create_user_and_login(async_client, "detail")

    # Create question
    create_response = await async_client.post(
        "/api/v1/questions",
        json={
            "title": "Detail test question for API",
            "body": "This is a detailed question about the API.",
            "tags": ["api", "test"],
        },
    )
    question_id = create_response.json()["id"]

    # Get detail
    response = await async_client.get(f"/api/v1/questions/{question_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == question_id
    assert "body_html" in data


@pytest.mark.asyncio
async def test_create_answer(async_client: AsyncClient):
    """Test creating an answer to a question."""
    # Create question author
    await _create_user_and_login(async_client, "qauthor")

    # Create question
    create_response = await async_client.post(
        "/api/v1/questions",
        json={
            "title": "Question that needs answers for testing",
            "body": "Please help me with this question.",
            "tags": ["help"],
        },
    )
    question_id = create_response.json()["id"]

    # Create answer author
    await _create_user_and_login(async_client, "answerer")

    # Create answer
    response = await async_client.post(
        f"/api/v1/questions/{question_id}/answers",
        json={
            "body": "Here is the answer to your question with detailed explanation.",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["body"] == "Here is the answer to your question with detailed explanation."


@pytest.mark.asyncio
async def test_vote_on_question(async_client: AsyncClient):
    """Test voting on a question."""
    # Create question author
    await _create_user_and_login(async_client, "vqauthor")

    # Create question
    create_response = await async_client.post(
        "/api/v1/questions",
        json={
            "title": "Question for voting test in the API",
            "body": "This question will be voted on.",
            "tags": ["test"],
        },
    )
    question_id = create_response.json()["id"]

    # Create voter
    await _create_user_and_login(async_client, "voter")

    # Vote up
    response = await async_client.post(
        "/api/v1/votes",
        json={
            "target_type": "question",
            "target_id": question_id,
            "direction": 1,
        },
    )
    assert response.status_code == 201
    assert response.json()["vote_count"] == 1


@pytest.mark.asyncio
async def test_cannot_vote_own_content(async_client: AsyncClient):
    """Test that users cannot vote on their own content."""
    # Create user and question
    await _create_user_and_login(async_client, "selfvote")

    create_response = await async_client.post(
        "/api/v1/questions",
        json={
            "title": "My own question for self-vote test",
            "body": "I cannot vote on my own question.",
            "tags": ["test"],
        },
    )
    question_id = create_response.json()["id"]

    # Try to vote on own question
    response = await async_client.post(
        "/api/v1/votes",
        json={
            "target_type": "question",
            "target_id": question_id,
            "direction": 1,
        },
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_search_questions(async_client: AsyncClient):
    """Test searching questions."""
    await _create_user_and_login(async_client, "searcher")

    # Create questions with different titles
    await async_client.post(
        "/api/v1/questions",
        json={
            "title": "Python async programming guide",
            "body": "How to use async/await in Python effectively.",
            "tags": ["python"],
        },
    )
    await async_client.post(
        "/api/v1/questions",
        json={
            "title": "JavaScript Promises tutorial",
            "body": "Understanding Promises in JavaScript.",
            "tags": ["javascript"],
        },
    )

    # Search for Python
    response = await async_client.get("/api/v1/questions", params={"search": "Python"})
    assert response.status_code == 200
    data = response.json()
    assert len(data["data"]) == 1
    assert "Python" in data["data"][0]["title"]


@pytest.mark.asyncio
async def test_list_tags(async_client: AsyncClient):
    """Test listing tags."""
    response = await async_client.get("/api/v1/tags")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert isinstance(data["data"], list)
