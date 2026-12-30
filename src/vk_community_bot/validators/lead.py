"""Pure validators for lead-form fields. No I/O and no VK API calls."""

from __future__ import annotations

import re

from vk_community_bot.texts import SERVICES

_NAME_RE = re.compile(r"^[A-Za-zА-Яа-яЁё](?:[A-Za-zА-Яа-яЁё '\-]{0,58}[A-Za-zА-Яа-яЁё])?$")
_NON_DIGIT_RE = re.compile(r"\D+")
_SKIP_COMMENTS = {"", "-", "нет", "пропустить", "skip", "no"}


class ValidationError(ValueError):
    """Raised when a lead-form field cannot be accepted."""


def validate_name(raw: str) -> str:
    name = " ".join(raw.split())
    if not 2 <= len(name) <= 60:
        raise ValidationError("invalid name length")
    if not _NAME_RE.fullmatch(name):
        raise ValidationError("invalid name characters")
    return name


def normalize_phone(raw: str) -> str:
    digits = _NON_DIGIT_RE.sub("", raw)
    if len(digits) == 11 and digits.startswith("8"):
        digits = "7" + digits[1:]
    elif len(digits) == 10 and digits.startswith("9"):
        digits = "7" + digits
    if len(digits) != 11 or not digits.startswith("7"):
        raise ValidationError("invalid phone")
    return f"+{digits[0]} ({digits[1:4]}) {digits[4:7]}-{digits[7:9]}-{digits[9:11]}"


def validate_phone(raw: str) -> str:
    return normalize_phone(raw)


def validate_service(raw: str) -> str:
    value = " ".join(raw.split())
    for service in SERVICES:
        if value.casefold() == service.casefold():
            return service
    raise ValidationError("unknown service")


def validate_comment(raw: str) -> str:
    comment = raw.strip()
    if comment.casefold() in _SKIP_COMMENTS:
        return ""
    if len(comment) > 500:
        raise ValidationError("comment too long")
    return comment
