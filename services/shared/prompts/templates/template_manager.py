from services.shared.prompts.registry import registry
from services.shared.prompts.templates.search import ar as search_ar
from services.shared.prompts.templates.search import en as search_en
from services.shared.prompts.templates.search import fr as search_fr
from services.shared.prompts.templates.search import mutli as search_multi
from services.shared.prompts.templates.summarizer import ar as summarizer_ar
from services.shared.prompts.templates.summarizer import en as summarizer_en
from services.shared.prompts.templates.summarizer import fr as summarizer_fr
from services.shared.prompts.templates.chatbot import multilang as chatbot_multilang


registry.register("summarizer", "ar", summarizer_ar.TEMPLATES)
registry.register("summarizer", "en", summarizer_en.TEMPLATES)
registry.register("summarizer", "fr", summarizer_fr.TEMPLATES)

registry.register("search", "ar", search_ar.TEMPLATES)
registry.register("search", "en", search_en.TEMPLATES)
registry.register("search", "fr", search_fr.TEMPLATES)

registry.register("chatbot", "multi", chatbot_multilang.TEMPLATES)


PROMPTS_BY_LANGUAGE = {
    "fr": search_fr.TEMPLATES["variations"],
    "en": search_en.TEMPLATES["variations"],
    "ar": search_ar.TEMPLATES["variations"],
}


def get_multi_lang_variations_prompt(query: str) -> str:
    return search_multi.PROMPT_MULTI_LANG.format(query=query)


def get_variations_prompt(language: str, query: str) -> str:
    lang = (language or "").strip().lower()
    if lang in PROMPTS_BY_LANGUAGE:
        return PROMPTS_BY_LANGUAGE[lang].format(query=query)

    # Unknown language: use expanded multilingual prompt for better coverage
    return get_multi_lang_variations_prompt(query=query)

