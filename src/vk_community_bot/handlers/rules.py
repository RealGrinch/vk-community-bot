"""Custom dispatch rules."""

from __future__ import annotations

from vkbottle.bot import Message, rules

from vk_community_bot.handlers.payload import payload_cmd, payload_dict
from vk_community_bot.runtime import get_context


class AdminRule(rules.ABCRule[Message]):
    async def check(self, message: Message) -> bool:
        from_id = message.from_id
        return from_id is not None and from_id in get_context().settings.admin_id_set


class FaqRule(rules.ABCRule[Message]):
    async def check(self, message: Message) -> dict[str, str] | bool:
        faq = get_context().faq
        payload = payload_dict(message)
        if payload.get("cmd") == "faq":
            topic = str(payload.get("topic") or "")
            answer = faq.answer_for(topic) if topic else None
            if answer is not None:
                return {"faq_topic": topic, "faq_answer": answer}

        match = faq.match(message.text)
        if match is None:
            return False
        return {"faq_topic": match.topic, "faq_answer": match.answer}


class CommandOrTextRule(rules.ABCRule[Message]):
    def __init__(self, *, commands: set[str], texts: set[str]) -> None:
        self._commands = commands
        self._texts = {item.casefold() for item in texts}

    async def check(self, message: Message) -> bool:
        command = payload_cmd(message)
        if command is not None and command in self._commands:
            return True
        text = (message.text or "").strip().casefold()
        return text in self._texts
