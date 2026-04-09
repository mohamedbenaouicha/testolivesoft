from config.logging import get_logger

logger = get_logger(__name__)


class ChatToolRouter:
    def __init__(self, enabled: bool = False) -> None:
        self.enabled = enabled

    async def route(self, user_message: str) -> dict | None:
        if not self.enabled:
            return None
        logger.info("Chatbot tool router placeholder invoked")
        return None
