"""VK keyboards for the main menu and the lead form."""

from vk_community_bot.keyboards.lead import (
    cancel_keyboard,
    confirm_keyboard,
    service_keyboard,
    skip_comment_keyboard,
)
from vk_community_bot.keyboards.main import main_menu_keyboard

__all__ = [
    "cancel_keyboard",
    "confirm_keyboard",
    "main_menu_keyboard",
    "service_keyboard",
    "skip_comment_keyboard",
]
