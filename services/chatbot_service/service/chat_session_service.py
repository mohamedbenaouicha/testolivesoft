from typing import AsyncGenerator

from config.logging import get_logger
from services.chatbot_service.service.chatbot_manager import get_chatbot_manager
from services.chatbot_service.service.chatbot_timeout_scheduler import get_chatbot_timeout_scheduler

logger = get_logger(__name__)


class ChatSessionService:
    def __init__(self) -> None:
        self._manager = get_chatbot_manager()
        self._conversation_service = self._manager.conversation_service()
        self._scheduler = get_chatbot_timeout_scheduler()

    def list_conversations(self, user_id: str) -> list[dict]:
        return self._conversation_service.list_conversations(user_id)

    def list_messages(self, user_id: str, conv_id: str, limit: int | None = None) -> list[dict]:
        self._conversation_service.ensure_conversation(user_id, conv_id)
        return self._conversation_service.list_messages(conv_id, limit=limit)

    def create_conversation(self, user_id: str) -> dict:
        return self._conversation_service.create_conversation(user_id)

    def update_title(self, user_id: str, conv_id: str, title: str) -> dict:
        self._conversation_service.ensure_conversation(user_id, conv_id)
        updated = self._conversation_service.update_conversation(conv_id, {"title": title.strip()})
        return updated or {}

    def delete_conversation(self, user_id: str, conv_id: str) -> bool:
        self._conversation_service.ensure_conversation(user_id, conv_id)
        return self._conversation_service.delete_conversation(conv_id)

    async def end_conversation(self, user_id: str, conv_id: str) -> dict:
        conversation = self._conversation_service.ensure_conversation(user_id, conv_id)
        messages = self._conversation_service.list_messages(conv_id)
        result = await self._manager.generate_title_and_summary(
            conversation=conversation,
            messages=messages,
        )
        self._scheduler.cancel(conv_id)
        self._conversation_service.update_conversation(conv_id, {"status": "archived"})
        return result

    async def start_stream(
        self,
        *,
        user_id: str,
        message: str,
        conv_id: str | None = None,
    ) -> dict:
        user_message = (message or "").strip()
        if not user_message:
            raise ValueError("message is required")

        if conv_id:
            conversation = self._conversation_service.ensure_conversation(user_id, conv_id)
        else:
            conversation = self._conversation_service.create_conversation(user_id)

        self._scheduler.touch(conversation["conv_id"])

        long_memory = None
        if not bool(conversation.get("long_memory_seeded")):
            long_memory = self._manager.build_long_memory(user_id, conversation["conv_id"])
        if long_memory is None:
            long_memory = "None"

        injected_long_memory = bool(long_memory and long_memory.strip() and long_memory != "None")
        long_memory_for_prompt = long_memory
        if injected_long_memory:
            self._conversation_service.add_message(
                conversation["conv_id"],
                role="system",
                content=(
                    "Long-term memory (facts from prior conversations):\n"
                    f"{long_memory}\n"
                    "Use this memory when relevant. Do not invent facts."
                ),
            )
            self._conversation_service.mark_long_memory_seeded(conversation["conv_id"])
            long_memory_for_prompt = "None"

        user_msg_record = self._conversation_service.add_message(
            conversation["conv_id"],
            role="user",
            content=user_message,
        )

        async def token_stream() -> AsyncGenerator[str, None]:
            assistant_text = ""
            all_messages = self._conversation_service.list_messages(conversation["conv_id"])
            history_messages = all_messages[:-1] if all_messages else []
            async for token in self._manager.stream_chat(
                user_id=user_id,
                conversation=conversation,
                history_messages=history_messages,
                user_message=user_message,
                long_memory=long_memory_for_prompt,
            ):
                assistant_text += token
                yield token
            if assistant_text.strip():
                self._conversation_service.add_message(
                    conversation["conv_id"],
                    role="assistant",
                    content=assistant_text,
                )

        return {
            "conversation": conversation,
            "user_message": user_msg_record,
            "token_stream": token_stream(),
            "injected_long_memory": injected_long_memory,
            "long_memory": long_memory,
        }


_chat_session_service: ChatSessionService | None = None


def get_chat_session_service() -> ChatSessionService:
    global _chat_session_service
    if _chat_session_service is None:
        _chat_session_service = ChatSessionService()
    return _chat_session_service
