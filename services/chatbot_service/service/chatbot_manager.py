from __future__ import annotations

from typing import AsyncGenerator, List

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

from config.config import get_chatbot_config
from config.logging import get_logger
from services.chatbot_service.service.chat_pipeline import ChatPipeline
from services.chatbot_service.service.conversation_service import ConversationService
from services.chatbot_service.service.memory_service import MemoryService
from services.chatbot_service.service.tool_router import ChatToolRouter
from services.shared.prompts.registry import registry
from services.shared.prompts.templates import template_manager as _template_manager

_TEMPLATES_LOADED = _template_manager

logger = get_logger(__name__)


class ChatbotManager:
    def __init__(self) -> None:
        cfg = get_chatbot_config()
        self._conversation_service = ConversationService()
        self._memory_service = MemoryService(cfg["short_term_max_messages"])
        self._llm_path = cfg["llm_path"]
        self._chatbot_model = cfg["chatbot_model"]
        self._title_model = cfg["chatbot_title_model"]
        self._summary_model = cfg["chatbot_summary_model"]
        self._api_key = cfg["api_key"]
        self._temperature = cfg["temperature"]
        self._summary_max_messages = cfg["summary_max_messages"]
        self._default_language = "multi"

        base_url = self._base_url_from_path(self._llm_path)
        self._chat_llm = ChatOllama(
            model=self._chatbot_model,
            base_url=base_url,
            temperature=self._temperature,
        )
        self._title_llm = ChatOllama(
            model=self._title_model,
            base_url=base_url,
            temperature=0.2,
        )
        self._summary_llm = ChatOllama(
            model=self._summary_model,
            base_url=base_url,
            temperature=0.2,
        )
        self._tool_router = ChatToolRouter(enabled=False)
        self._pipeline = ChatPipeline(
            llm=self._chat_llm,
            memory_service=self._memory_service,
            tool_router=self._tool_router,
        )

    @staticmethod
    def _base_url_from_path(path: str) -> str:
        value = (path or "").strip().rstrip("/")
        if "/api/" in value:
            return value.split("/api/", 1)[0]
        return value

    def _get_prompt(self, key: str) -> str:
        lang = self._default_language
        try:
            return registry.get("chatbot", lang, key, fallback_lang="multi")
        except KeyError as exc:
            raise ValueError(f"Prompt key not found: {key}") from exc

    @staticmethod
    def _coalesce_memory(text: str | None) -> str:
        if text and text.strip():
            return text.strip()
        return "None"

    def _build_long_memory(self, user_id: str, current_conv_id: str) -> str:
        summaries = self._conversation_service.list_recent_summaries(
            user_id,
            exclude_conv_id=current_conv_id,
            limit=3,
        )
        if not summaries:
            return "None"
        blocks: List[str] = []
        for idx, convo in enumerate(summaries, start=1):
            title = (convo.get("title") or "").strip() or f"Conversation {idx}"
            summary = (convo.get("summary") or "").strip()
            if not summary:
                continue
            blocks.append(f"[{idx}] {title}\n{summary}")
        combined = "\n\n".join(blocks) if blocks else "None"
        logger.info(
            "Chatbot long memory built user_id=%s conv_id=%s summaries=%s chars=%s",
            user_id,
            current_conv_id,
            len(blocks),
            len(combined or ""),
        )
        return combined

    def build_long_memory(self, user_id: str, current_conv_id: str) -> str:
        return self._build_long_memory(user_id, current_conv_id)

    @staticmethod
    def _format_conversation(messages: List[dict]) -> str:
        lines: List[str] = []
        for msg in messages:
            role = (msg.get("role") or "").strip().lower()
            prefix = "User" if role == "user" else "Assistant"
            content = str(msg.get("content") or "").strip()
            if not content:
                continue
            lines.append(f"{prefix}: {content}")
        return "\n".join(lines).strip()

    def conversation_service(self) -> ConversationService:
        return self._conversation_service

    async def stream_chat(
        self,
        *,
        user_id: str,
        conversation: dict,
        history_messages: List[dict],
        user_message: str,
        long_memory: str | None = None,
    ) -> AsyncGenerator[str, None]:
        if long_memory is None:
            long_memory = "None"
        prompt_text = self._get_prompt("oss_chat")
        system_prompt = prompt_text.format(long_memory=long_memory)
        async for token in self._pipeline.stream(
            system_prompt=system_prompt,
            history_messages=history_messages,
            user_message=user_message,
        ):
            yield token

    async def generate_title_and_summary(
        self,
        *,
        conversation: dict,
        messages: List[dict],
    ) -> dict:
        limited_messages = messages[-self._summary_max_messages :]
        convo_text = self._format_conversation(limited_messages)
        if not convo_text:
            return {"title": "", "summary": ""}

        title_prompt = ChatPromptTemplate.from_messages(
            [("system", self._get_prompt("qwen_title")), ("human", "{conversation}")]
        )
        summary_prompt = ChatPromptTemplate.from_messages(
            [("system", self._get_prompt("qwen_summary")), ("human", "{conversation}")]
        )

        title_raw = await (title_prompt | self._title_llm).ainvoke({"conversation": convo_text})
        summary_raw = await (summary_prompt | self._summary_llm).ainvoke({"conversation": convo_text})

        title = str(getattr(title_raw, "content", title_raw)).strip().strip('"').strip("'")
        summary = str(getattr(summary_raw, "content", summary_raw)).strip()

        updated = self._conversation_service.update_conversation(
            conversation["conv_id"],
            {"title": title, "summary": summary},
        )
        return {
            "conv_id": conversation["conv_id"],
            "title": (updated or {}).get("title", title),
            "summary": (updated or {}).get("summary", summary),
        }


_chatbot_manager: ChatbotManager | None = None


def get_chatbot_manager() -> ChatbotManager:
    global _chatbot_manager
    if _chatbot_manager is None:
        _chatbot_manager = ChatbotManager()
    return _chatbot_manager
