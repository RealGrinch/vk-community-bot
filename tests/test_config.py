"""Settings parsing from environment-like values."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from vk_community_bot.config import Settings


def test_settings_parse_comma_separated_admin_ids() -> None:
    settings = Settings(
        _env_file=None,
        vk_group_token="vk1.a.test-token",
        admin_ids="111, 222,333",
        database_path=Path("data/bot.db"),
    )
    assert settings.admin_ids == [111, 222, 333]
    assert settings.admin_id_set == frozenset({111, 222, 333})
    assert settings.vk_group_token.get_secret_value() == "vk1.a.test-token"


def test_settings_require_token() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, admin_ids="1")


def test_settings_reject_unknown_log_level() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, vk_group_token="token", log_level="verbose")
