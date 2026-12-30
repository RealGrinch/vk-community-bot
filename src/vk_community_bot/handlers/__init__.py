"""Handler labelers loaded into the bot in priority order."""

from vkbottle.bot import BotLabeler

from vk_community_bot.handlers.admin import admin_labeler
from vk_community_bot.handlers.fallback import fallback_labeler
from vk_community_bot.handlers.faq import faq_labeler
from vk_community_bot.handlers.lead import lead_labeler
from vk_community_bot.handlers.start import start_labeler

LABELERS: tuple[BotLabeler, ...] = (
    admin_labeler,
    start_labeler,
    lead_labeler,
    faq_labeler,
    fallback_labeler,
)

__all__ = ["LABELERS"]
