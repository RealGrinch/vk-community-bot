"""Keyword FAQ matcher. First matching topic wins."""

from __future__ import annotations

from dataclasses import dataclass

from vk_community_bot.texts import FAQ_ANSWERS

FAQ_KEYWORDS: dict[str, tuple[str, ...]] = {
    "prices": ("цена", "цены", "стоимость", "прайс", "сколько стоит", "price"),
    "timelines": ("срок", "сроки", "когда будет", "как долго", "timeline"),
    "portfolio": ("портфолио", "кейс", "кейсы", "работы", "portfolio"),
    "contacts": ("контакт", "контакты", "адрес", "телефон студии", "связаться", "почта"),
    "services": ("услуга", "услуги", "что делаете", "чем занимаетесь"),
    "payment": ("оплата", "оплатить", "договор", "предоплата"),
}


@dataclass(frozen=True, slots=True)
class FaqMatch:
    topic: str
    answer: str


class FaqService:
    def __init__(
        self,
        keywords: dict[str, tuple[str, ...]] | None = None,
        answers: dict[str, str] | None = None,
        community_name: str = "Lumen Studio",
    ) -> None:
        self._keywords = keywords or FAQ_KEYWORDS
        self._answers = answers or FAQ_ANSWERS
        self._community_name = community_name

    def answer_for(self, topic: str) -> str | None:
        template = self._answers.get(topic)
        if template is None:
            return None
        return template.format(community_name=self._community_name)

    def match(self, text: str | None) -> FaqMatch | None:
        if not text:
            return None
        haystack = text.casefold()
        for topic, needles in self._keywords.items():
            if any(needle.casefold() in haystack for needle in needles):
                answer = self.answer_for(topic)
                if answer is None:
                    continue
                return FaqMatch(topic=topic, answer=answer)
        return None
