"""Sliding-window anti-flood limiter."""

from vk_community_bot.services.antiflood import AntiFloodService


def test_antiflood_allows_messages_under_limit() -> None:
    limiter = AntiFloodService(max_messages=3, window_seconds=10)
    assert limiter.allow(1, now=100.0)
    assert limiter.allow(1, now=101.0)
    assert limiter.allow(1, now=102.0)
    assert limiter.allow(1, now=103.0) is False


def test_antiflood_resets_after_window() -> None:
    limiter = AntiFloodService(max_messages=2, window_seconds=5)
    assert limiter.allow(7, now=10.0)
    assert limiter.allow(7, now=11.0)
    assert limiter.allow(7, now=12.0) is False
    assert limiter.allow(7, now=16.1)


def test_antiflood_tracks_users_independently() -> None:
    limiter = AntiFloodService(max_messages=1, window_seconds=10)
    assert limiter.allow(1, now=1.0)
    assert limiter.allow(2, now=1.0)
    assert limiter.allow(1, now=1.5) is False
