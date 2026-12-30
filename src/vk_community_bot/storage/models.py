"""Dataclasses returned by the storage layer."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class UserRecord:
    vk_id: int
    first_seen_at: datetime
    last_seen_at: datetime
    message_count: int


@dataclass(frozen=True, slots=True)
class Lead:
    id: int
    vk_id: int
    name: str
    phone: str
    service: str
    comment: str
    created_at: datetime


@dataclass(frozen=True, slots=True)
class StatsSnapshot:
    users: int
    messages: int
    leads_total: int
    leads_today: int
