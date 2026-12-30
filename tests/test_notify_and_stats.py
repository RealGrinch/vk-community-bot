"""Pure formatters used by admin notifications and /stats."""

from datetime import UTC, datetime

from vk_community_bot.services.notify import format_lead_notification
from vk_community_bot.services.stats import format_stats
from vk_community_bot.storage.models import Lead, StatsSnapshot


def test_format_lead_notification_includes_profile_link() -> None:
    lead = Lead(
        id=9,
        vk_id=12345,
        name="Анна",
        phone="+7 (999) 123-45-67",
        service="Сайт",
        comment="",
        created_at=datetime(2026, 12, 30, tzinfo=UTC),
    )
    text = format_lead_notification(lead)
    assert "Новая заявка #9" in text
    assert "https://vk.com/id12345" in text
    assert "Комментарий: —" in text


def test_format_stats_includes_all_counters() -> None:
    text = format_stats(StatsSnapshot(users=4, messages=20, leads_total=3, leads_today=1))
    assert "Пользователи: 4" in text
    assert "Сообщения: 20" in text
    assert "Заявки всего: 3" in text
    assert "Заявки сегодня (UTC): 1" in text
