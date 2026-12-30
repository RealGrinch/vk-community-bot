"""Lead-form validators."""

from __future__ import annotations

import pytest

from vk_community_bot.validators.lead import (
    ValidationError,
    normalize_phone,
    validate_comment,
    validate_name,
    validate_phone,
    validate_service,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Анна", "Анна"),
        ("  Иван   Петров ", "Иван Петров"),
        ("Anna-Maria", "Anna-Maria"),
        ("O'Neill", "O'Neill"),
        ("Ёлка", "Ёлка"),
    ],
)
def test_validate_name_accepts_human_names(raw: str, expected: str) -> None:
    assert validate_name(raw) == expected


@pytest.mark.parametrize("raw", ["", "A", "12345", "Анна_1", "x" * 61, "-Анна"])
def test_validate_name_rejects_invalid_values(raw: str) -> None:
    with pytest.raises(ValidationError):
        validate_name(raw)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("+7 999 123-45-67", "+7 (999) 123-45-67"),
        ("8 (999) 123 45 67", "+7 (999) 123-45-67"),
        ("79991234567", "+7 (999) 123-45-67"),
        ("89991234567", "+7 (999) 123-45-67"),
        ("9991234567", "+7 (999) 123-45-67"),
        ("+7(999)123-45-67", "+7 (999) 123-45-67"),
    ],
)
def test_normalize_phone_accepts_russian_formats(raw: str, expected: str) -> None:
    assert normalize_phone(raw) == expected
    assert validate_phone(raw) == expected


@pytest.mark.parametrize(
    "raw",
    ["", "123", "1234567890", "+1 202 555 0143", "7999123456", "phone"],
)
def test_validate_phone_rejects_invalid_numbers(raw: str) -> None:
    with pytest.raises(ValidationError):
        validate_phone(raw)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Сайт", "Сайт"),
        ("дизайн", "Дизайн"),
        (" РЕКЛАМА ", "Реклама"),
        ("консультация", "Консультация"),
    ],
)
def test_validate_service_is_case_insensitive(raw: str, expected: str) -> None:
    assert validate_service(raw) == expected


def test_validate_service_rejects_unknown_value() -> None:
    with pytest.raises(ValidationError):
        validate_service("крипта")


@pytest.mark.parametrize("raw", ["", "  ", "-", "нет", "Пропустить", "skip"])
def test_validate_comment_treats_skip_tokens_as_empty(raw: str) -> None:
    assert validate_comment(raw) == ""


def test_validate_comment_keeps_short_text() -> None:
    assert validate_comment("  Нужен лендинг к пятнице  ") == "Нужен лендинг к пятнице"


def test_validate_comment_rejects_too_long_text() -> None:
    with pytest.raises(ValidationError):
        validate_comment("я" * 501)
