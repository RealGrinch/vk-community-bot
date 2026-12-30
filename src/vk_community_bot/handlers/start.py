"""Welcome, main menu, and help."""

from __future__ import annotations

from vkbottle.bot import BotLabeler, Message, rules

from vk_community_bot.handlers.payload import payload_cmd
from vk_community_bot.handlers.rules import CommandOrTextRule
from vk_community_bot.keyboards.main import main_menu_keyboard
from vk_community_bot.runtime import clear_dialog_state, get_context
from vk_community_bot.texts import HELP, WELCOME

start_labeler = BotLabeler()
start_labeler.auto_rules = [rules.PeerRule(from_chat=False)]
start_labeler.vbml_ignore_case = True

_HELP_TEXTS = {"помощь", "help", "/help"}


@start_labeler.private_message(
    CommandOrTextRule(
        commands={"start", "menu", "help"},
        texts={
            "начать",
            "start",
            "/start",
            "меню",
            "menu",
            "/menu",
            "помощь",
            "help",
            "/help",
        },
    )
)
async def start_handler(message: Message) -> None:
    if message.peer_id is not None:
        await clear_dialog_state(message.peer_id)

    context = get_context()
    command_text = (message.text or "").strip().casefold()
    if payload_cmd(message) == "help" or command_text in _HELP_TEXTS:
        await message.answer(HELP, keyboard=main_menu_keyboard())
        return

    await message.answer(
        WELCOME.format(community_name=context.settings.community_name),
        keyboard=main_menu_keyboard(),
    )
