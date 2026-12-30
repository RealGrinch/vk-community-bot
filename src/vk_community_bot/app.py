"""Bot factory: wiring labelers, middleware, storage, and lifecycle hooks."""

from __future__ import annotations

import logging

from vkbottle import GroupEventType, GroupTypes
from vkbottle.bot import Bot

from vk_community_bot.config import Settings
from vk_community_bot.handlers import LABELERS
from vk_community_bot.handlers.admin import export_directory
from vk_community_bot.handlers.middleware import GuardMiddleware
from vk_community_bot.keyboards.main import main_menu_keyboard
from vk_community_bot.runtime import AppContext, set_context
from vk_community_bot.services.antiflood import AntiFloodService
from vk_community_bot.services.faq import FaqService
from vk_community_bot.services.notify import AdminNotifier
from vk_community_bot.storage.database import Database
from vk_community_bot.storage.repositories import LeadRepository, UserRepository
from vk_community_bot.texts import WELCOME

logger = logging.getLogger(__name__)


def build_context(settings: Settings, bot: Bot, database: Database) -> AppContext:
    return AppContext(
        settings=settings,
        database=database,
        users=UserRepository(database),
        leads=LeadRepository(database),
        faq=FaqService(community_name=settings.community_name),
        antiflood=AntiFloodService(
            max_messages=settings.flood_max_messages,
            window_seconds=settings.flood_window_seconds,
        ),
        notifier=AdminNotifier(bot.api, settings.admin_ids),
        export_dir=export_directory(settings.database_path),
        state_dispenser=bot.state_dispenser,
    )


def create_bot(settings: Settings) -> tuple[Bot, Database]:
    database = Database(settings.database_path)
    bot = Bot(token=settings.vk_group_token.get_secret_value())
    context = build_context(settings, bot, database)
    set_context(context)

    bot.labeler.vbml_ignore_case = True
    bot.labeler.message_view.register_middleware(GuardMiddleware)
    for labeler in LABELERS:
        bot.labeler.load(labeler)

    @bot.error_handler.register_undefined_error_handler
    async def handle_unexpected(error: Exception) -> None:
        logger.exception("Unhandled bot error: %s", error)

    @bot.on.raw_event(GroupEventType.GROUP_JOIN, dataclass=GroupTypes.GroupJoin)
    async def on_group_join(event: GroupTypes.GroupJoin) -> None:
        await _greet_user(bot, settings, event.object.user_id)

    @bot.on.raw_event(GroupEventType.MESSAGE_ALLOW, dataclass=GroupTypes.MessageAllow)
    async def on_message_allow(event: GroupTypes.MessageAllow) -> None:
        await _greet_user(bot, settings, event.object.user_id)

    async def on_startup() -> None:
        await database.connect()
        context.export_dir.mkdir(parents=True, exist_ok=True)
        logger.info(
            "Bot started for community %s with %s admin(s)",
            settings.vk_group_id or "unknown",
            len(settings.admin_ids),
        )

    async def on_shutdown() -> None:
        await database.close()
        logger.info("Bot stopped")

    bot.on_startup.append(on_startup)
    bot.on_shutdown.append(on_shutdown)
    return bot, database


async def _greet_user(bot: Bot, settings: Settings, user_id: int | None) -> None:
    if user_id is None:
        return
    try:
        await bot.api.messages.send(
            user_id=user_id,
            message=WELCOME.format(community_name=settings.community_name),
            keyboard=main_menu_keyboard(),
            random_id=0,
        )
    except Exception:
        logger.exception("Failed to greet user %s", user_id)
