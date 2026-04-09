from typing import List

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage


class MemoryService:
    def __init__(self, short_term_max_messages: int) -> None:
        self._short_term_max_messages = max(short_term_max_messages, 1)

    @staticmethod
    def _normalize_role(value: str | None) -> str:
        return (value or "").strip().lower()

    def window_messages(self, messages: List[dict]) -> List[BaseMessage]:
        system_messages = [m for m in messages if self._normalize_role(m.get("role")) == "system"]
        latest_system = system_messages[-1] if system_messages else None

        non_system = [m for m in messages if self._normalize_role(m.get("role")) != "system"]
        items = non_system[-self._short_term_max_messages :] if self._short_term_max_messages else non_system

        history: List[BaseMessage] = []
        if latest_system:
            system_content = str(latest_system.get("content") or "").strip()
            if system_content:
                history.append(SystemMessage(content=system_content))

        for msg in items:
            role = self._normalize_role(msg.get("role"))
            content = str(msg.get("content") or "").strip()
            if not content:
                continue
            if role == "user":
                history.append(HumanMessage(content=content))
            elif role in {"assistant", "ai"}:
                history.append(AIMessage(content=content))
            elif role == "system":
                history.append(SystemMessage(content=content))
        return history
