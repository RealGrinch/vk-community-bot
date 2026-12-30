"""CLI entry point: python -m vk_community_bot."""

from __future__ import annotations

import logging
import sys

from pydantic import ValidationError

from vk_community_bot.app import create_bot
from vk_community_bot.config import get_settings
from vk_community_bot.logging_setup import setup_logging

logger = logging.getLogger(__name__)


def main() -> None:
    try:
        settings = get_settings()
    except ValidationError as error:
        sys.stderr.write(
            "Invalid configuration. Copy .env.example to .env and set VK_GROUP_TOKEN.\n"
        )
        sys.stderr.write(str(error) + "\n")
        raise SystemExit(2) from error

    setup_logging(settings.log_level, settings.log_file)
    logger.info("Starting VK community demo bot")
    bot, _database = create_bot(settings)
    bot.run()


if __name__ == "__main__":
    main()
