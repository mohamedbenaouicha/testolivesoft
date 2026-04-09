from pathlib import Path


def get_chatbot_dashboard_html() -> str:
    path = Path(__file__).resolve().parent / "chatbot.html"
    return path.read_text(encoding="utf-8")
