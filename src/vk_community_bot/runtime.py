"""Process-wide application context shared by handlers and middleware."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from vkbottle.dispatch import ABCStateDispenser

from vk_community_bot.config import Settings
from vk_community_bot.services.antiflood import AntiFloodService
from vk_community_bot.services.faq import FaqService
from vk_community_bot.services.notify import AdminNotifier
from vk_community_bot.storage.database import Database
from vk_community_bot.storage.repositories import LeadRepository, UserRepository


@dataclass(slots=True)
class AppContext:
    settings: Settings
    database: Database
    users: UserRepository
    leads: LeadRepository
    faq: FaqService
    antiflood: AntiFloodService
    notifier: AdminNotifier
    export_dir: Path
    state_dispenser: ABCStateDispenser


_context: AppContext | None = None


def set_context(context: AppContext) -> None:
    global _context
    _context = context


def get_context() -> AppContext:
    if _context is None:
        raise RuntimeError("Application context is not initialized")
    return _context


def reset_context() -> None:
    global _context
    _context = None


async def clear_dialog_state(peer_id: int) -> None:
    await get_context().state_dispenser.delete(peer_id)
