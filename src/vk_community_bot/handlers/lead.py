"""Step-by-step lead form with FSM states."""

from __future__ import annotations

import logging
from typing import Any

from vkbottle.bot import BotLabeler, Message, rules

from vk_community_bot.handlers.payload import payload_cmd, payload_dict
from vk_community_bot.handlers.rules import CommandOrTextRule
from vk_community_bot.keyboards.lead import (
    cancel_keyboard,
    confirm_keyboard,
    service_keyboard,
    skip_comment_keyboard,
)
from vk_community_bot.keyboards.main import main_menu_keyboard
from vk_community_bot.runtime import clear_dialog_state, get_context
from vk_community_bot.states.lead import LeadForm
from vk_community_bot.texts import (
    LEAD_ASK_COMMENT,
    LEAD_ASK_PHONE,
    LEAD_ASK_SERVICE,
    LEAD_CANCELLED,
    LEAD_CONFIRM,
    LEAD_INVALID_COMMENT,
    LEAD_INVALID_CONFIRM,
    LEAD_INVALID_NAME,
    LEAD_INVALID_PHONE,
    LEAD_INVALID_SERVICE,
    LEAD_SAVED,
    LEAD_START,
)
from vk_community_bot.validators.lead import (
    ValidationError,
    validate_comment,
    validate_name,
    validate_phone,
    validate_service,
)

logger = logging.getLogger(__name__)

lead_labeler = BotLabeler()
lead_labeler.auto_rules = [rules.PeerRule(from_chat=False)]
lead_labeler.vbml_ignore_case = True


def _state_payload(message: Message) -> dict[str, Any]:
    if message.state_peer is None:
        return {}
    return dict(message.state_peer.payload)


async def _set_state(message: Message, state: LeadForm, **payload: Any) -> None:
    await get_context().state_dispenser.set(message.peer_id, state, **payload)


@lead_labeler.private_message(
    CommandOrTextRule(
        commands={"lead", "restart_lead"},
        texts={"оставить заявку", "заявка", "/lead", "заполнить заново"},
    )
)
async def begin_lead(message: Message) -> None:
    await _set_state(message, LeadForm.NAME)
    await message.answer(LEAD_START, keyboard=cancel_keyboard())


@lead_labeler.private_message(
    CommandOrTextRule(
        commands={"cancel"},
        texts={"отмена", "cancel", "/cancel"},
    )
)
async def cancel_lead(message: Message) -> None:
    await clear_dialog_state(message.peer_id)
    await message.answer(LEAD_CANCELLED, keyboard=main_menu_keyboard())


@lead_labeler.private_message(state=LeadForm.NAME)
async def lead_name(message: Message) -> None:
    try:
        name = validate_name(message.text or "")
    except ValidationError:
        await message.answer(LEAD_INVALID_NAME, keyboard=cancel_keyboard())
        return
    await _set_state(message, LeadForm.PHONE, name=name)
    await message.answer(LEAD_ASK_PHONE.format(name=name), keyboard=cancel_keyboard())


@lead_labeler.private_message(state=LeadForm.PHONE)
async def lead_phone(message: Message) -> None:
    payload = _state_payload(message)
    try:
        phone = validate_phone(message.text or "")
    except ValidationError:
        await message.answer(LEAD_INVALID_PHONE, keyboard=cancel_keyboard())
        return
    await _set_state(message, LeadForm.SERVICE, name=payload.get("name", ""), phone=phone)
    await message.answer(LEAD_ASK_SERVICE, keyboard=service_keyboard())


@lead_labeler.private_message(state=LeadForm.SERVICE)
async def lead_service(message: Message) -> None:
    payload = _state_payload(message)
    raw_service = str(payload_dict(message).get("service") or message.text or "")
    try:
        service = validate_service(raw_service)
    except ValidationError:
        await message.answer(LEAD_INVALID_SERVICE, keyboard=service_keyboard())
        return
    await _set_state(
        message,
        LeadForm.COMMENT,
        name=payload.get("name", ""),
        phone=payload.get("phone", ""),
        service=service,
    )
    await message.answer(LEAD_ASK_COMMENT, keyboard=skip_comment_keyboard())


@lead_labeler.private_message(state=LeadForm.COMMENT)
async def lead_comment(message: Message) -> None:
    payload = _state_payload(message)
    raw = "" if payload_cmd(message) == "skip_comment" else (message.text or "")
    try:
        comment = validate_comment(raw)
    except ValidationError:
        await message.answer(LEAD_INVALID_COMMENT, keyboard=skip_comment_keyboard())
        return

    draft = {
        "name": str(payload.get("name", "")),
        "phone": str(payload.get("phone", "")),
        "service": str(payload.get("service", "")),
        "comment": comment,
    }
    await _set_state(message, LeadForm.CONFIRM, **draft)
    await message.answer(
        LEAD_CONFIRM.format(
            name=draft["name"],
            phone=draft["phone"],
            service=draft["service"],
            comment=draft["comment"] or "—",
        ),
        keyboard=confirm_keyboard(),
    )


@lead_labeler.private_message(state=LeadForm.CONFIRM)
async def lead_confirm(message: Message) -> None:
    command = payload_cmd(message)
    text = (message.text or "").strip().casefold()
    if command != "confirm" and text not in {"отправить", "да", "подтвердить"}:
        await message.answer(LEAD_INVALID_CONFIRM, keyboard=confirm_keyboard())
        return

    payload = _state_payload(message)
    context = get_context()
    lead = await context.leads.create(
        vk_id=message.from_id or 0,
        name=str(payload.get("name", "")),
        phone=str(payload.get("phone", "")),
        service=str(payload.get("service", "")),
        comment=str(payload.get("comment", "")),
    )
    await clear_dialog_state(message.peer_id)
    logger.info("Stored lead #%s from user %s", lead.id, lead.vk_id)
    await context.notifier.notify_new_lead(lead)
    await message.answer(LEAD_SAVED, keyboard=main_menu_keyboard())
