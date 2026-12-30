"""Last-resort reply when no other handler matched."""

from __future__ import annotations

from vkbottle.bot import BotLabeler, Message, rules

from vk_community_bot.keyboards.main import main_menu_keyboard
from vk_community_bot.texts import MENU_HINT

fallback_labeler = BotLabeler()
fallback_labeler.auto_rules = [rules.PeerRule(from_chat=False)]


@fallback_labeler.private_message()
async def fallback_handler(message: Message) -> None:
    await message.answer(MENU_HINT, keyboard=main_menu_keyboard())
