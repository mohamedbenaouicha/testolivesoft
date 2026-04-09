import os
from pathlib import Path
from dotenv import load_dotenv

from utils.indexing import build_transcription_index


# ─────────────────────────────────────────────
# ENV LOADING
# ─────────────────────────────────────────────

def _load_env():
    app_env = os.getenv("APP_ENV", "dev")
    env_file = Path(__file__).resolve().parent / f".env.{app_env}"
    load_dotenv(dotenv_path=env_file, override=True)

_load_env()


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def _env(key: str, fallback=None):
    return os.getenv(key, fallback)

def _env_int(key: str, fallback: int) -> int:
    return int(os.getenv(key) or fallback)

def _env_float(key: str, fallback: float) -> float:
    return float(os.getenv(key) or fallback)

def _env_bool(key: str, fallback: bool) -> bool:
    val = os.getenv(key)
    if val is None:
        return fallback
    return val.lower() in ("true", "1", "yes")

def _env_list(key: str) -> list[str]:
    val = os.getenv(key, "").strip()
    if not val:
        return []
    return [item.strip() for item in val.split(",")]


# ─────────────────────────────────────────────
# CLASSES
# ─────────────────────────────────────────────

class ElasticSettings:
    def __init__(self, host: str, port: int, protocol: str = "http", api_key: str = None):
        self.host = host
        self.port = port
        self.protocol = protocol
        self.api_key = api_key

    @property
    def endpoint(self) -> str:
        return f"{self.protocol}://{self.host}:{self.port}"


class TranscriptionSource:
    def __init__(
        self,
        source: str,
        path: str,
        language: str = "ar",
        language_input: str | None = None,
        language_output: str | None = None,
        organization_name: str | None = None,
        index_name: str | None = None,
    ):
        self.source = source
        self.path = path
        self.language_input = language_input or language
        self.language_output = language_output or self.language_input
        self.language = self.language_input
        self.organization_name = organization_name
        self._index_name = (index_name or "").strip() or None

    @property
    def index(self) -> str:
        if self._index_name:
            return self._index_name
        return build_transcription_index(self.organization_name, self.source)


class TranscriptionSettings:
    def __init__(
        self,
        model: str = "large-v3",
        device: str = "auto",
        device_index: int = 0,
        compute_type: str = "default",
        samplerate: int = 16000,
        block_size: int = 7,
        black_words: list[str] = None,
        topic_list: list[str] = None,
    ):
        self.model = model
        self.device = device
        self.device_index = device_index
        self.compute_type = compute_type
        self.samplerate = samplerate
        self.block_size = block_size
        self.black_words = black_words or []
        self.topic_list = topic_list or []


# ─────────────────────────────────────────────
# CONFIG FUNCTIONS
# ─────────────────────────────────────────────

def get_elastic_settings() -> ElasticSettings:
    return ElasticSettings(
        host=_env("ELASTIC_HOST", "localhost"),
        port=_env_int("ELASTIC_PORT", 9200),
        protocol=_env("ELASTIC_PROTOCOL", "http"),
        api_key=_env("ELASTIC_API_KEY"),
    )


def get_live_transcription_config() -> dict:
    return {
        "source_name":                  _env("TRANSCRIPTION_SOURCE_NAME", "diwanfm"),
        "source_url":                   _env("TRANSCRIPTION_SOURCE_URL", "https://streaming.diwanfm.net/stream"),
        "language":                     _env("TRANSCRIPTION_LANGUAGE", "ar"),
        "bulk_size":                    _env_int("TRANSCRIPTION_BULK_SIZE", 10),
        "model":                        _env("TRANSCRIPTION_MODEL", "large-v3"),
        "device":                       _env("TRANSCRIPTION_DEVICE", "cuda"),
        "device_index":                 _env_int("TRANSCRIPTION_DEVICE_INDEX", 0),
        "compute_type":                 _env("TRANSCRIPTION_COMPUTE_TYPE", "float16"),
        "samplerate":                   _env_int("TRANSCRIPTION_SAMPLERATE", 16000),
        "block_size":                   _env_int("TRANSCRIPTION_BLOCK_SIZE", 7),
        "black_words":                  _env_list("TRANSCRIPTION_BLACK_WORDS"),
        "topic_list":                   _env_list("TRANSCRIPTION_TOPIC_LIST"),
        "elastic_host":                 _env("ELASTIC_HOST", "localhost"),
        "elastic_port":                 _env_int("ELASTIC_PORT", 9200),
        "elastic_protocol":             _env("ELASTIC_PROTOCOL", "http"),
        "elastic_api_key":              _env("ELASTIC_API_KEY"),
        "llm_path":                     _env("LLM_PATH", "http://localhost:11434/api/generate"),
        "llm_model":                    _env("LLM_MODEL", "gpt-oss:120b"),
        "llm_topic_model":              _env("LLM_TOPIC_MODEL", "gpt-oss:120b"),
        "llm_search_variations_model":  _env("LLM_SEARCH_VARIATIONS_MODEL", "qwen2.5:7b"),
        "llm_api_key":                  _env("LLM_API_KEY"),
        "whisper_path":                 _env("WHISPER_SERVER_PATH", "http://localhost:8000/v1/audio/transcriptions"),
        "whisper_api_key":              _env("WHISPER_SERVER_API_KEY"),
        "whisper_timeout":              _env_float("WHISPER_SERVER_TIMEOUT", 120.0),
    }


def get_analytics_config() -> dict:
    return {
        "cache_ttl_seconds":    _env_int("ANALYTICS_CACHE_TTL_SECONDS", 20),
        "stale_ttl_seconds":    _env_int("ANALYTICS_STALE_TTL_SECONDS", 90),
        "max_cache_entries":    _env_int("ANALYTICS_MAX_CACHE_ENTRIES", 256),
        "top_terms_size":       _env_int("ANALYTICS_TOP_TERMS_SIZE", 25),
        "index_pattern":        _env("ANALYTICS_INDEX_PATTERN", "transcriptions_*"),
    }


def get_chatbot_config() -> dict:
    return {
        "llm_path":                 _env("LLM_PATH", "http://localhost:11434/api/generate"),
        "chatbot_model":            _env("CHATBOT_MODEL", "gpt-oss:120b"),
        "chatbot_title_model":      _env("CHATBOT_TITLE_MODEL", "qwen2.5:7b"),
        "chatbot_summary_model":    _env("CHATBOT_SUMMARY_MODEL", "qwen2.5:7b"),
        "api_key":                  _env("LLM_API_KEY"),
        "temperature":              _env_float("CHATBOT_TEMPERATURE", 0.2),
        "short_term_max_messages":  _env_int("CHATBOT_SHORT_TERM_MAX_MESSAGES", 20),
        "summary_max_messages":     _env_int("CHATBOT_SUMMARY_MAX_MESSAGES", 80),
        "default_language":         _env("CHATBOT_DEFAULT_LANGUAGE", "en"),
        "inactivity_minutes":       _env_int("CHATBOT_INACTIVITY_MINUTES", 20),
        "timeout_poll_seconds":     _env_int("CHATBOT_TIMEOUT_POLL_SECONDS", 300),
    }