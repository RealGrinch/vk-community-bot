"""Main menu keyboard shown after the welcome message."""

from vkbottle import Keyboard, KeyboardButtonColor, Text


def main_menu_keyboard() -> str:
    keyboard = (
        Keyboard(one_time=False, inline=False)
        .add(Text("Оставить заявку", {"cmd": "lead"}), color=KeyboardButtonColor.POSITIVE)
        .row()
        .add(Text("Услуги и цены", {"cmd": "faq", "topic": "prices"}))
        .add(Text("Сроки", {"cmd": "faq", "topic": "timelines"}))
        .row()
        .add(Text("Контакты", {"cmd": "faq", "topic": "contacts"}))
        .add(Text("Помощь", {"cmd": "help"}))
    )
    return keyboard.get_json()
