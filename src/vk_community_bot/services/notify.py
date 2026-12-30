"""Notify community admins about new leads."""

from __future__ import annotations

import logging
from collections.abc import Sequence

from vkbottle import VKAPIError
from vkbottle.api import ABCAPI

from vk_community_bot.storage.models import Lead
from vk_community_bot.texts import ADMIN_NEW_LEAD

logger = logging.getLogger(__name__)


def format_lead_notification(lead: Lead) -> str:
    comment = lead.comment or "—"
    return ADMIN_NEW_LEAD.format(
        lead_id=lead.id,
        name=lead.name,
        phone=lead.phone,
        service=lead.service,
        comment=comment,
        vk_id=lead.vk_id,
    )


class AdminNotifier:
    def __init__(self, api: ABCAPI, admin_ids: Sequence[int]) -> None:
        self._api = api
        self._admin_ids = tuple(admin_ids)

    async def notify_new_lead(self, lead: Lead) -> None:
        if not self._admin_ids:
            logger.warning("New lead #%s stored, but ADMIN_IDS is empty", lead.id)
            return

        message = format_lead_notification(lead)
        for admin_id in self._admin_ids:
            try:
                await self._api.messages.send(
                    user_id=admin_id,
                    message=message,
                    random_id=0,
                )
            except VKAPIError:
                logger.exception(
                    "Failed to notify admin %s about lead #%s. "
                    "The admin must message the community first.",
                    admin_id,
                    lead.id,
                )
            else:
                logger.info("Notified admin %s about lead #%s", admin_id, lead.id)
