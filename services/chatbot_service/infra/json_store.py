import json
from pathlib import Path
from typing import Any, List

from filelock import FileLock


DATA_DIR = Path(__file__).resolve().parents[3] / "data"


def _ensure_file(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with open(path, "w", encoding="utf-8") as f:
            json.dump([], f)


def read_list(filename: str) -> List[dict[str, Any]]:
    path = DATA_DIR / filename
    _ensure_file(path)
    lock = FileLock(str(path) + ".lock", timeout=10)
    with lock:
        with open(path, "r", encoding="utf-8-sig") as f:
            try:
                payload = json.load(f)
            except json.JSONDecodeError:
                return []
    if isinstance(payload, list):
        return payload
    return []


def write_list(filename: str, data: List[dict[str, Any]]) -> None:
    path = DATA_DIR / filename
    _ensure_file(path)
    lock = FileLock(str(path) + ".lock", timeout=10)
    with lock:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
