"""Keyboards used while the lead form is active."""

from vkbottle import Keyboard, KeyboardButtonColor, Text

from vk_community_bot.texts import SERVICES


def cancel_keyboard() -> str:
    return (
        Keyboard(one_time=False, inline=False)
        .add(Text("Отмена", {"cmd": "cancel"}), color=KeyboardButtonColor.NEGATIVE)
        .add(Text("Меню", {"cmd": "menu"}))
        .get_json()
    )


def service_keyboard() -> str:
    keyboard = Keyboard(one_time=False, inline=False)
    for index, service in enumerate(SERVICES):
        if index and index % 2 == 0:
            keyboard.row()
        keyboard.add(Text(service, {"cmd": "service", "service": service}))
    keyboard.row()
    keyboard.add(Text("Отмена", {"cmd": "cancel"}), color=KeyboardButtonColor.NEGATIVE)
    return keyboard.get_json()


def skip_comment_keyboard() -> str:
    return (
        Keyboard(one_time=False, inline=False)
        .add(Text("Пропустить", {"cmd": "skip_comment"}), color=KeyboardButtonColor.PRIMARY)
        .row()
        .add(Text("Отмена", {"cmd": "cancel"}), color=KeyboardButtonColor.NEGATIVE)
        .get_json()
    )


def confirm_keyboard() -> str:
    return (
        Keyboard(one_time=False, inline=False)
        .add(Text("Отправить", {"cmd": "confirm"}), color=KeyboardButtonColor.POSITIVE)
        .row()
        .add(Text("Заполнить заново", {"cmd": "restart_lead"}))
        .add(Text("Отмена", {"cmd": "cancel"}), color=KeyboardButtonColor.NEGATIVE)
        .get_json()
    )
