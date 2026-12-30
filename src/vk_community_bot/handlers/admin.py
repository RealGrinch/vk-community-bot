"""Admin commands: /stats and /export."""

from __future__ import annotations

import logging
from pathlib import Path

from vkbottle import VKAPIError
from vkbottle.bot import BotLabeler, Message, rules
from vkbottle.tools import DocMessagesUploader

from vk_community_bot.handlers.rules import AdminRule, CommandOrTextRule
from vk_community_bot.runtime import get_context
from vk_community_bot.services.export import leads_to_csv, write_leads_csv
from vk_community_bot.services.stats import format_stats
from vk_community_bot.storage.repositories import collect_stats
from vk_community_bot.texts import (
    ADMIN_EXPORT_CAPTION,
    ADMIN_EXPORT_EMPTY,
    ADMIN_EXPORT_FALLBACK,
    ADMIN_ONLY,
)

logger = logging.getLogger(__name__)

admin_labeler = BotLabeler()
admin_labeler.auto_rules = [rules.PeerRule(from_chat=False)]
admin_labeler.vbml_ignore_case = True


@admin_labeler.private_message(
    CommandOrTextRule(
        commands={"stats", "export"},
        texts={"/stats", "stats", "/export", "export"},
    )
)
async def admin_gate(message: Message) -> None:
    if not await AdminRule().check(message):
        await message.answer(ADMIN_ONLY)
        return

    text = (message.text or "").strip().casefold()
    if text in {"/stats", "stats"}:
        await _send_stats(message)
        return
    await _send_export(message)


async def _send_stats(message: Message) -> None:
    context = get_context()
    snapshot = await collect_stats(context.users, context.leads)
    await message.answer(format_stats(snapshot))


async def _send_export(message: Message) -> None:
    context = get_context()
    leads = await context.leads.list_all()
    if not leads:
        await message.answer(ADMIN_EXPORT_EMPTY)
        return

    csv_path = write_leads_csv(leads, context.export_dir)
    caption = ADMIN_EXPORT_CAPTION.format(count=len(leads))
    try:
        uploader = DocMessagesUploader(message.ctx_api)
        attachment = await uploader.upload(
            file_source=str(csv_path),
            peer_id=message.peer_id,
            title=csv_path.name,
        )
        await message.answer(caption, attachment=attachment)
    except (VKAPIError, OSError, ValueError):
        logger.exception("CSV upload failed, sending a text preview")
        preview = _preview_csv(leads_to_csv(leads))
        await message.answer(ADMIN_EXPORT_FALLBACK.format(preview=preview))


def _preview_csv(document: str, *, limit: int = 1500) -> str:
    if len(document) <= limit:
        return document
    return document[:limit] + "\n…"


def export_directory(database_path: Path) -> Path:
    return database_path.parent / "exports"
