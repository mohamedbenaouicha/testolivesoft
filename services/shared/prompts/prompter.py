from services.shared.prompts.registry import registry
from services.shared.prompts import templates as templates_module

_TEMPLATES_LOADED = templates_module


class Prompter:
    SUPPORTED_LANGUAGES = {"ar", "en", "fr"}
    DEFAULT_LANGUAGE = "ar"

    def __init__(self, language: str = "ar"):
        self.language = self._normalize_language(language)

    @staticmethod
    def _normalize_language(language: str | None) -> str:
        value = (language or "en").strip().lower().replace("_", "-")
        if "-" in value:
            value = value.split("-", 1)[0]
        if not value:
            return Prompter.DEFAULT_LANGUAGE
        if value not in Prompter.SUPPORTED_LANGUAGES:
            return Prompter.DEFAULT_LANGUAGE
        return value

    def generate(self, key: str, **kwargs) -> str:
        lang = self._normalize_language(kwargs.get("output_language") or self.language)
        try:
            template = registry.get(
                "summarizer",
                lang,
                key,
                fallback_lang=self.DEFAULT_LANGUAGE,
            )
        except KeyError as exc:
            raise ValueError(f"Prompt key not found: {key}") from exc
        return template.format(**kwargs)
