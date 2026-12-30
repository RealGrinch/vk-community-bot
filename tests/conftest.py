"""Shared fixtures. Tests never call the VK API."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

import pytest

from vk_community_bot.storage.database import Database
from vk_community_bot.storage.repositories import LeadRepository, UserRepository


@pytest.fixture
async def database(tmp_path: Path) -> AsyncIterator[Database]:
    db = Database(tmp_path / "test.db")
    await db.connect()
    try:
        yield db
    finally:
        await db.close()


@pytest.fixture
def users(database: Database) -> UserRepository:
    return UserRepository(database)


@pytest.fixture
def leads(database: Database) -> LeadRepository:
    return LeadRepository(database)
