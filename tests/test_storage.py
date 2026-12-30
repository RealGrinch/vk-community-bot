"""SQLite repositories without network calls."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from vk_community_bot.storage.repositories import LeadRepository, UserRepository, collect_stats


async def test_touch_creates_and_increments_user(users: UserRepository) -> None:
    first = await users.touch(101)
    second = await users.touch(101)

    assert first.vk_id == 101
    assert first.message_count == 1
    assert second.message_count == 2
    assert await users.count() == 1
    assert await users.total_messages() == 2


async def test_create_and_list_leads(leads: LeadRepository) -> None:
    created = await leads.create(
        vk_id=202,
        name="Анна",
        phone="+7 (999) 123-45-67",
        service="Сайт",
        comment="Нужен лендинг",
    )

    stored = await leads.get(created.id)
    assert stored is not None
    assert stored.name == "Анна"
    assert stored.phone == "+7 (999) 123-45-67"
    assert stored.service == "Сайт"
    assert stored.comment == "Нужен лендинг"

    all_leads = await leads.list_all()
    assert [lead.id for lead in all_leads] == [created.id]
    assert await leads.count() == 1


async def test_collect_stats_counts_today_separately(
    users: UserRepository,
    leads: LeadRepository,
) -> None:
    await users.touch(1)
    await users.touch(2)
    today = datetime(2026, 12, 30, 12, 0, tzinfo=UTC)
    yesterday = today - timedelta(days=1)

    await leads.create(
        vk_id=1,
        name="Иван",
        phone="+7 (999) 000-00-01",
        service="Дизайн",
        comment="",
        created_at=yesterday,
    )
    await leads.create(
        vk_id=2,
        name="Мария",
        phone="+7 (999) 000-00-02",
        service="Реклама",
        comment="Срочно",
        created_at=today,
    )

    snapshot = await collect_stats(users, leads, now=today)
    assert snapshot.users == 2
    assert snapshot.messages == 2
    assert snapshot.leads_total == 2
    assert snapshot.leads_today == 1
