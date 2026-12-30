"""Message middleware: ignore community echoes, persist activity, apply anti-flood."""

from __future__ import annotations

import logging

from vkbottle import BaseMiddleware
from vkbottle.bot import Message

from vk_community_bot.runtime import get_context
from vk_community_bot.texts import FLOOD

logger = logging.getLogger(__name__)


class GuardMiddleware(BaseMiddleware[Message]):
    async def pre(self) -> None:
        message = self.event
        if message.out:
            self.stop("skip outgoing message")
        if message.from_id is None or message.from_id < 0:
            self.stop("skip community or unknown sender")

        context = get_context()
        await context.users.touch(message.from_id)

        if not context.antiflood.allow(message.from_id):
            logger.info("Anti-flood blocked user %s", message.from_id)
            await message.answer(FLOOD)
            self.stop("flood")

    async def post(self) -> None:
        message = self.event
        logger.debug(
            "Handled message from %s: %r",
            message.from_id,
            (message.text or "")[:120],
        )
