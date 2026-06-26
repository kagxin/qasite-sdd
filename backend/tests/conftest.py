"""Pytest configuration and fixtures for QASite tests."""

import asyncio
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.database import Base, get_db

# Import all models to ensure they are registered with Base
from app.models import *  # noqa: F401, F403

# Use a separate test database
# If DATABASE_URL already points to a test database, use it directly
if "/qasite_test" in settings.DATABASE_URL:
    TEST_DATABASE_URL = settings.DATABASE_URL
else:
    TEST_DATABASE_URL = settings.DATABASE_URL.replace("/qasite", "/qasite_test")


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def db_engine():
    """Create a fresh test database engine for each test."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    # Drop and recreate tables for complete isolation
    async with engine.begin() as conn:
        await conn.execute(text("DROP TABLE IF EXISTS votes CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS reputation_logs CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS refresh_tokens CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS question_tags CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS answers CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS questions CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS tags CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS users CASCADE"))
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture
async def async_client(db_engine) -> AsyncGenerator[AsyncClient, None]:
    """Provide an async HTTP client for testing the API."""
    from app.main import app

    test_session_factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        async with test_session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()
