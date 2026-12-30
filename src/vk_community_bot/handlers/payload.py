"""Helpers for reading VK button payloads."""

from __future__ import annotations

from typing import Any

from vkbottle.bot import Message


def payload_dict(message: Message) -> dict[str, Any]:
    parsed = message.get_payload_json()
    return parsed if isinstance(parsed, dict) else {}


def payload_cmd(message: Message) -> str | None:
    command = payload_dict(message).get("cmd")
    return str(command) if command is not None else None
