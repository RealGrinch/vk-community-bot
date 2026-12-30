"""Repositories for users, leads, and aggregate stats."""

from __future__ import annotations

from datetime import UTC, datetime

import aiosqlite

from vk_community_bot.storage.database import Database
from vk_community_bot.storage.models import Lead, StatsSnapshot, UserRecord


def utc_now() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


def _parse_dt(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=UTC)
    return parsed


def _lead_from_row(row: aiosqlite.Row) -> Lead:
    return Lead(
        id=int(row["id"]),
        vk_id=int(row["vk_id"]),
        name=str(row["name"]),
        phone=str(row["phone"]),
        service=str(row["service"]),
        comment=str(row["comment"]),
        created_at=_parse_dt(str(row["created_at"])),
    )


class UserRepository:
    def __init__(self, database: Database) -> None:
        self._database = database

    async def touch(self, vk_id: int, *, at: datetime | None = None) -> UserRecord:
        moment = (at or utc_now()).isoformat()
        connection = self._database.connection
        await connection.execute(
            """
            INSERT INTO users (vk_id, first_seen_at, last_seen_at, message_count)
            VALUES (?, ?, ?, 1)
            ON CONFLICT(vk_id) DO UPDATE SET
                last_seen_at = excluded.last_seen_at,
                message_count = users.message_count + 1
            """,
            (vk_id, moment, moment),
        )
        await connection.commit()
        cursor = await connection.execute("SELECT * FROM users WHERE vk_id = ?", (vk_id,))
        row = await cursor.fetchone()
        if row is None:
            raise RuntimeError(f"Failed to persist user {vk_id}")
        return UserRecord(
            vk_id=int(row["vk_id"]),
            first_seen_at=_parse_dt(str(row["first_seen_at"])),
            last_seen_at=_parse_dt(str(row["last_seen_at"])),
            message_count=int(row["message_count"]),
        )

    async def count(self) -> int:
        cursor = await self._database.connection.execute("SELECT COUNT(*) AS n FROM users")
        row = await cursor.fetchone()
        return int(row["n"]) if row is not None else 0

    async def total_messages(self) -> int:
        cursor = await self._database.connection.execute(
            "SELECT COALESCE(SUM(message_count), 0) AS n FROM users"
        )
        row = await cursor.fetchone()
        return int(row["n"]) if row is not None else 0


class LeadRepository:
    def __init__(self, database: Database) -> None:
        self._database = database

    async def create(
        self,
        *,
        vk_id: int,
        name: str,
        phone: str,
        service: str,
        comment: str,
        created_at: datetime | None = None,
    ) -> Lead:
        moment = created_at or utc_now()
        connection = self._database.connection
        cursor = await connection.execute(
            """
            INSERT INTO leads (vk_id, name, phone, service, comment, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (vk_id, name, phone, service, comment, moment.isoformat()),
        )
        await connection.commit()
        lead_id = cursor.lastrowid
        if lead_id is None:
            raise RuntimeError("Failed to insert lead")
        stored = await self.get(int(lead_id))
        if stored is None:
            raise RuntimeError("Inserted lead was not found")
        return stored

    async def get(self, lead_id: int) -> Lead | None:
        cursor = await self._database.connection.execute(
            "SELECT * FROM leads WHERE id = ?",
            (lead_id,),
        )
        row = await cursor.fetchone()
        return _lead_from_row(row) if row is not None else None

    async def list_all(self) -> list[Lead]:
        cursor = await self._database.connection.execute("SELECT * FROM leads ORDER BY id ASC")
        rows = await cursor.fetchall()
        return [_lead_from_row(row) for row in rows]

    async def count(self) -> int:
        cursor = await self._database.connection.execute("SELECT COUNT(*) AS n FROM leads")
        row = await cursor.fetchone()
        return int(row["n"]) if row is not None else 0

    async def count_on_date(self, day: datetime) -> int:
        prefix = day.astimezone(UTC).date().isoformat()
        cursor = await self._database.connection.execute(
            "SELECT COUNT(*) AS n FROM leads WHERE created_at LIKE ?",
            (f"{prefix}%",),
        )
        row = await cursor.fetchone()
        return int(row["n"]) if row is not None else 0


async def collect_stats(
    users: UserRepository,
    leads: LeadRepository,
    *,
    now: datetime | None = None,
) -> StatsSnapshot:
    moment = now or utc_now()
    return StatsSnapshot(
        users=await users.count(),
        messages=await users.total_messages(),
        leads_total=await leads.count(),
        leads_today=await leads.count_on_date(moment),
    )
