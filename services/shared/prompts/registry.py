class TemplateRegistry:
    def __init__(self) -> None:
        self._templates: dict[str, dict[str, dict[str, str]]] = {}

    def register(self, domain: str, language: str, templates: dict[str, str]) -> None:
        if not domain or not language:
            raise ValueError("Domain and language are required to register templates.")
        if not isinstance(templates, dict):
            raise TypeError("Templates must be a dict of key -> template string.")
        self._templates.setdefault(domain, {})[language] = templates

    def get(self, domain: str, language: str, key: str, fallback_lang: str | None = None) -> str:
        domain_templates = self._templates.get(domain, {})
        lang_templates = domain_templates.get(language) or (
            domain_templates.get(fallback_lang) if fallback_lang else None
        )
        if not lang_templates:
            raise KeyError(f"No templates registered for domain={domain} language={language}.")
        if key not in lang_templates:
            raise KeyError(f"Prompt key not found: {key}")
        return lang_templates[key]


registry = TemplateRegistry()
