from typing import AsyncGenerator, List

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from config.logging import get_logger
from services.chatbot_service.service.memory_service import MemoryService
from services.chatbot_service.service.tool_router import ChatToolRouter

logger = get_logger(__name__)


class ChatPipeline:
    def __init__(
        self,
        *,
        llm,
        memory_service: MemoryService,
        tool_router: ChatToolRouter,
    ) -> None:
        self._llm = llm
        self._memory_service = memory_service
        self._tool_router = tool_router

    @staticmethod
    def _build_prompt(system_prompt: str) -> ChatPromptTemplate:
        return ChatPromptTemplate.from_messages(
            [
                ("system", system_prompt),
                MessagesPlaceholder("history"),
                ("human", "{input}"),
            ]
        )

    async def stream(
        self,
        *,
        system_prompt: str,
        history_messages: List[dict],
        user_message: str,
    ) -> AsyncGenerator[str, None]:
        tool_plan = await self._tool_router.route(user_message)
        if tool_plan is not None:
            logger.info("Chatbot tool router selected tool_plan=%s", tool_plan)

        history_window = self._memory_service.window_messages(history_messages)
        prompt = self._build_prompt(system_prompt)
        chain = prompt | self._llm
        payload = {
            "history": history_window,
            "input": user_message,
        }
        async for chunk in chain.astream(payload):
            text = getattr(chunk, "content", None)
            if text is None:
                text = str(chunk)
            if text:
                yield text
