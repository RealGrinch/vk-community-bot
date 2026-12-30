"""FAQ keyword matching."""

from vk_community_bot.services.faq import FaqService


def test_faq_matches_price_keywords() -> None:
    match = FaqService().match("Подскажите цены на сайт")
    assert match is not None
    assert match.topic == "prices"
    assert "25 000" in match.answer


def test_faq_matches_menu_topic_answer() -> None:
    answer = FaqService(community_name="Demo Hub").answer_for("contacts")
    assert answer is not None
    assert "Demo Hub" in answer


def test_faq_returns_none_for_unknown_text() -> None:
    assert FaqService().match("расскажите анекдот") is None
    assert FaqService().match("") is None
    assert FaqService().match(None) is None
