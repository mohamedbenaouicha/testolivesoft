import re


def _normalize_index_part(value: str | None, fallback: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9_-]+", "_", (value or "").strip().lower()).strip("_")
    return normalized or fallback


def build_transcription_index(organization_name: str | None, source_name: str | None) -> str:
    org = _normalize_index_part(organization_name, "org")
    source = _normalize_index_part(source_name, "source")
    return f"transcription_{org}_{source}"
