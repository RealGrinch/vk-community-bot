"""Application settings loaded from environment variables and an optional .env file."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Annotated, Any

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


def _split_csv_ints(value: Any) -> Any:
    if value is None or value == "":
        return []
    if isinstance(value, str):
        parts = [part.strip() for part in value.split(",") if part.strip()]
        return [int(part) for part in parts]
    return value


class Settings(BaseSettings):
    """Runtime configuration. Secrets stay in the environment, never in source."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    vk_group_token: SecretStr
    vk_group_id: int | None = None
    admin_ids: Annotated[list[int], NoDecode] = Field(default_factory=list)
    database_path: Path = Path("data/bot.db")
    log_level: str = "INFO"
    log_file: Path | None = Path("logs/bot.log")
    flood_max_messages: int = Field(default=6, ge=1)
    flood_window_seconds: float = Field(default=10.0, gt=0)
    community_name: str = "Lumen Studio"

    @field_validator("admin_ids", mode="before")
    @classmethod
    def parse_admin_ids(cls, value: Any) -> Any:
        return _split_csv_ints(value)

    @field_validator("log_level")
    @classmethod
    def normalize_log_level(cls, value: str) -> str:
        level = value.upper().strip()
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if level not in allowed:
            msg = f"LOG_LEVEL must be one of {sorted(allowed)}"
            raise ValueError(msg)
        return level

    @field_validator("log_file", mode="before")
    @classmethod
    def empty_log_file_to_none(cls, value: Any) -> Any:
        if value == "":
            return None
        return value

    @property
    def admin_id_set(self) -> frozenset[int]:
        return frozenset(self.admin_ids)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
