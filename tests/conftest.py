import logging
import os
import uuid
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
)

from api.core.database import Base
from api.core.config import settings
from api.main import app as fastapi_app
from api.src.keywords.models import User

# Test database URL for SQLite
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

default_user_id = uuid.UUID("b75365d9-7bf9-4f54-add5-aeab333a087b")
default_user_email = "test@example.com"
default_user_password = "testpassword123"


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    """Create test engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
    )
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db(test_engine) -> AsyncGenerator[None, None]:
    """Set up test database."""
    # Create all tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # Drop all tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Get a TestingSessionLocal instance."""
    # Create session factory
    TestingSessionLocal = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with TestingSessionLocal() as session:
        # Start with a clean slate for each test
        async with test_engine.begin() as conn:
            for table in reversed(Base.metadata.sorted_tables):
                await conn.execute(table.delete())

        yield session
        # Rollback all changes after each test
        logging.critical("Rolling back transaction")
        await session.rollback()


@pytest_asyncio.fixture(scope="function")
async def client(session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Get a TestClient instance."""
    from api.core.database import get_session

    # Override the database session
    async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
        yield session

    fastapi_app.dependency_overrides[get_session] = override_get_session

    transport = ASGITransport(app=fastapi_app)
    async with AsyncClient(transport=transport, base_url="http://test") as aclient:
        aclient.headers.update({"Host": "localhost"})
        yield aclient

    fastapi_app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def default_user(session: AsyncSession) -> AsyncGenerator[User, None]:
    """Create a test user."""
    default_user = User(
        id=default_user_id,
        email=default_user_email,
        password=default_user_password,
    )
    session.add(default_user)
    await session.commit()
    await session.refresh(default_user)
    yield default_user


@pytest_asyncio.fixture(scope="function")
async def default_user_headers(default_user: User) -> dict[str, str]:
    """Get headers with authentication token for test user."""
    # Note: You'll need to implement your own token creation logic here
    # based on your authentication system
    return {"Authorization": f"Bearer test_token"}