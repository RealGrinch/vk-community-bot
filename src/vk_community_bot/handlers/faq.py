"""FAQ auto-replies by keywords and menu buttons."""

from __future__ import annotations

from vkbottle.bot import BotLabeler, Message, rules

from vk_community_bot.handlers.rules import FaqRule
from vk_community_bot.keyboards.main import main_menu_keyboard

faq_labeler = BotLabeler()
faq_labeler.auto_rules = [rules.PeerRule(from_chat=False)]


@faq_labeler.private_message(FaqRule())
async def faq_handler(message: Message, faq_topic: str, faq_answer: str) -> None:
    del faq_topic
    await message.answer(faq_answer, keyboard=main_menu_keyboard())
