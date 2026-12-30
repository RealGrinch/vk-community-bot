"""Format admin statistics."""

from __future__ import annotations

from vk_community_bot.storage.models import StatsSnapshot
from vk_community_bot.texts import ADMIN_STATS


def format_stats(snapshot: StatsSnapshot) -> str:
    return ADMIN_STATS.format(
        users=snapshot.users,
        messages=snapshot.messages,
        leads_total=snapshot.leads_total,
        leads_today=snapshot.leads_today,
    )
