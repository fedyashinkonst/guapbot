from __future__ import annotations

import os
import pytest
from sqlalchemy.engine import make_url
from bot.db import build_engine
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from bot.models import Assignment, Base, User


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(scope="session")
async def session_factory() -> async_sessionmaker[AsyncSession]:
    test_url = os.getenv("GUAPBOT_TEST_DATABASE_URL")
    if test_url:
        # Tests delete rows between scenarios. Never use a real production DB.
        parsed = make_url(test_url)
        if parsed.host not in ("127.0.0.1", "localhost") or parsed.database != "guapbot_test":
            raise ValueError("Use a dedicated local PostgreSQL database named guapbot_test")
        engine = build_engine(test_url)
    else:
        engine = create_async_engine(
            "sqlite+aiosqlite:///:memory:",
            poolclass=StaticPool,
            connect_args={"check_same_thread": False},
        )
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    yield factory
    await engine.dispose()


@pytest.fixture(autouse=True)
async def clean_tables(session_factory) -> None:
    async with session_factory() as session:
        await session.execute(delete(Assignment))
        await session.execute(delete(User))
        await session.commit()


@pytest.fixture
async def session(session_factory) -> AsyncSession:
    async with session_factory() as active:
        yield active
