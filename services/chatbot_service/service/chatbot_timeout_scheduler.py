import asyncio
import contextlib
from datetime import datetime, timedelta, timezone

from config.config import get_chatbot_config
from config.logging import get_logger
from services.chatbot_service.service.chatbot_manager import get_chatbot_manager

logger = get_logger(__name__)


def _parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


class ChatbotTimeoutScheduler:
    def __init__(self) -> None:
        self._tasks: dict[str, asyncio.Task] = {}
        cfg = get_chatbot_config()
        self._inactivity = timedelta(minutes=int(cfg["inactivity_minutes"]))

    async def _archive_if_inactive(self, conv_id: str) -> None:
        await asyncio.sleep(self._inactivity.total_seconds())
        manager = get_chatbot_manager()
        service = manager.conversation_service()
        convo = service.get_conversation(conv_id)
        if not convo:
            return
        status = (convo.get("status") or "").strip().lower()
        if status in {"archived", "archiving"}:
            return

        last_raw = convo.get("last_activity_at") or convo.get("updated_at") or convo.get("created_at")
        last_dt = _parse_iso(last_raw)
        if not last_dt:
            return

        now = datetime.now(timezone.utc)
        if now - last_dt < self._inactivity:
            return

        try:
            service.update_conversation(conv_id, {"status": "archiving"})
            messages = service.list_messages(conv_id)
            await manager.generate_title_and_summary(conversation=convo, messages=messages)
            service.update_conversation(conv_id, {"status": "archived"})
            logger.info("Chatbot auto-archived conv_id=%s", conv_id)
        except Exception as exc:
            logger.exception("Chatbot auto-archive failed conv_id=%s error=%r", conv_id, exc)
            service.update_conversation(conv_id, {"status": "active"})

    def touch(self, conv_id: str) -> None:
        self.cancel(conv_id)
        self._tasks[conv_id] = asyncio.create_task(self._archive_if_inactive(conv_id))

    def cancel(self, conv_id: str) -> None:
        task = self._tasks.pop(conv_id, None)
        if not task:
            return
        task.cancel()

    async def shutdown(self) -> None:
        tasks = list(self._tasks.values())
        self._tasks.clear()
        for task in tasks:
            task.cancel()
        for task in tasks:
            with contextlib.suppress(asyncio.CancelledError):
                await task


_scheduler: ChatbotTimeoutScheduler | None = None


def get_chatbot_timeout_scheduler() -> ChatbotTimeoutScheduler:
    global _scheduler
    if _scheduler is None:
        _scheduler = ChatbotTimeoutScheduler()
    return _scheduler
