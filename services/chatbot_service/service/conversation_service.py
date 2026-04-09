from datetime import datetime, timezone
from typing import List, Optional
import uuid

from services.chatbot_service.infra.json_store import read_list, write_list
from config.logging import get_logger


CONVERSATIONS_FILE = "conversations.json"
MESSAGES_FILE = "messages.json"


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class ConversationService:
    DEFAULT_TITLE = "New Conversation"
    logger = get_logger(__name__)
    def list_conversations(self, user_id: str) -> List[dict]:
        conversations = read_list(CONVERSATIONS_FILE)
        items = [c for c in conversations if c.get("user_id") == user_id]
        return sorted(items, key=lambda c: c.get("created_at", ""), reverse=True)

    def list_all_conversations(self) -> List[dict]:
        conversations = read_list(CONVERSATIONS_FILE)
        return list(conversations)

    def list_recent_summaries(
        self,
        user_id: str,
        *,
        exclude_conv_id: str | None = None,
        limit: int = 3,
    ) -> List[dict]:
        conversations = [c for c in self.list_conversations(user_id) if (c.get("summary") or "").strip()]
        if exclude_conv_id:
            conversations = [c for c in conversations if c.get("conv_id") != exclude_conv_id]
        conversations = sorted(
            conversations,
            key=lambda c: c.get("updated_at") or c.get("created_at") or "",
            reverse=True,
        )
        picked = conversations[: max(limit, 0)]
        self.logger.info(
            "Chatbot long memory summaries user_id=%s exclude=%s total=%s picked=%s",
            user_id,
            exclude_conv_id,
            len(conversations),
            len(picked),
        )
        return picked

    def get_conversation(self, conv_id: str) -> Optional[dict]:
        conversations = read_list(CONVERSATIONS_FILE)
        for convo in conversations:
            if convo.get("conv_id") == conv_id:
                return convo
        return None

    def ensure_conversation(self, user_id: str, conv_id: str) -> dict:
        convo = self.get_conversation(conv_id)
        if convo is None:
            raise LookupError("Conversation not found.")
        if convo.get("user_id") != user_id:
            raise PermissionError("Conversation does not belong to user.")
        return convo

    def create_conversation(self, user_id: str, title: str | None = None) -> dict:
        conversations = read_list(CONVERSATIONS_FILE)
        now = _now_iso()
        safe_title = (title or "").strip() or self.DEFAULT_TITLE
        convo = {
            "conv_id": str(uuid.uuid4()),
            "user_id": user_id,
            "title": safe_title,
            "summary": "",
            "status": "active",
            "long_memory_seeded": False,
            "last_activity_at": now,
            "created_at": now,
            "updated_at": now,
        }
        conversations.append(convo)
        write_list(CONVERSATIONS_FILE, conversations)
        return convo

    def update_conversation(self, conv_id: str, updates: dict) -> Optional[dict]:
        conversations = read_list(CONVERSATIONS_FILE)
        for i, convo in enumerate(conversations):
            if convo.get("conv_id") != conv_id:
                continue
            merged = {**convo, **updates, "updated_at": _now_iso()}
            conversations[i] = merged
            write_list(CONVERSATIONS_FILE, conversations)
            return merged
        return None

    def mark_long_memory_seeded(self, conv_id: str) -> Optional[dict]:
        return self.update_conversation(conv_id, {"long_memory_seeded": True})

    def delete_conversation(self, conv_id: str) -> bool:
        conversations = read_list(CONVERSATIONS_FILE)
        messages = read_list(MESSAGES_FILE)
        new_conversations = [c for c in conversations if c.get("conv_id") != conv_id]
        if len(new_conversations) == len(conversations):
            return False
        new_messages = [m for m in messages if m.get("conv_id") != conv_id]
        write_list(CONVERSATIONS_FILE, new_conversations)
        write_list(MESSAGES_FILE, new_messages)
        return True


    def add_message(self, conv_id: str, role: str, content: str) -> dict:
        messages = read_list(MESSAGES_FILE)
        now = _now_iso()
        record = {
            "message_id": str(uuid.uuid4()),
            "conv_id": conv_id,
            "role": role,
            "content": content,
            "timestamp": now,
        }
        messages.append(record)
        write_list(MESSAGES_FILE, messages)
        self.update_conversation(conv_id, {"last_activity_at": now, "status": "active"})
        return record

    def list_messages(self, conv_id: str, limit: Optional[int] = None) -> List[dict]:
        messages = read_list(MESSAGES_FILE)
        items = [m for m in messages if m.get("conv_id") == conv_id]
        items = sorted(items, key=lambda m: m.get("timestamp", ""))
        if limit and limit > 0:
            return items[-limit:]
        return items
