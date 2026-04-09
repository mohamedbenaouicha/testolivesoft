import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from string import Template
from typing import Optional


TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "templates" / "email"


def _load_template(filename: str) -> Template:
    path = TEMPLATES_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Email template not found: {path}")
    content = path.read_text(encoding="utf-8")
    return Template(content)


def _smtp_config() -> dict:
    return {
        "host": os.getenv("SMTP_HOST"),
        "port": int(os.getenv("SMTP_PORT", "587")),
        "user": os.getenv("SMTP_USER"),
        "password": os.getenv("SMTP_PASSWORD"),
        "sender": os.getenv("SMTP_FROM"),
        "use_tls": str(os.getenv("SMTP_USE_TLS", "true")).lower() == "true",
        "timeout": int(os.getenv("SMTP_TIMEOUT_SECONDS", "10")),
    }


def _build_frontend_url(path_key: str) -> str:
    base = os.getenv("FRONTEND_URL")
    path = os.getenv(path_key)
    if not base or not path:
        raise RuntimeError("FRONTEND_URL and frontend path variables must be configured")
    base = base.rstrip("/")
    path = path.strip().strip('"').strip("'")
    if not path.startswith("/"):
        path = "/" + path
    return f"{base}{path}"


def send_account_credentials_email(
    *,
    to_email: str,
    recipient_name: str,
    invite_token: str,
    role: str,
    organization_name: Optional[str],
) -> None:
    config = _smtp_config()
    if not config["host"]:
        raise RuntimeError("SMTP_HOST is not configured")

    sender = config["sender"] or config["user"]
    if not sender:
        raise RuntimeError("SMTP_FROM (or SMTP_USER) must be configured")

    base_activate_url = _build_frontend_url("APP_ACTIVATE_PATH")
    joiner = "&" if "?" in base_activate_url else "?"
    activate_url = f"{base_activate_url}{joiner}token={invite_token}"
    support_email = os.getenv("SUPPORT_EMAIL", sender)

    context = {
        "recipient_name": recipient_name,
        "role": role,
        "organization_name": organization_name or "your organization",
        "activate_url": activate_url,
        "support_email": support_email,
    }

    html_template = _load_template("invite.html")
    text_template = _load_template("invite.txt")

    html_body = html_template.safe_substitute(context)
    text_body = text_template.safe_substitute(context)

    message = EmailMessage()
    message["Subject"] = f"Your {role.lower()} Account Access"
    message["From"] = sender
    message["To"] = to_email
    message.set_content(text_body)
    message.add_alternative(html_body, subtype="html")

    with smtplib.SMTP(config["host"], config["port"], timeout=config["timeout"]) as server:
        if config["use_tls"]:
            server.starttls()
        if config["user"] and config["password"]:
            server.login(config["user"], config["password"])
        server.send_message(message)


def send_password_reset_email(
    *,
    to_email: str,
    recipient_name: str,
    reset_token: str,
) -> None:
    config = _smtp_config()
    if not config["host"]:
        raise RuntimeError("SMTP_HOST is not configured")

    sender = config["sender"] or config["user"]
    if not sender:
        raise RuntimeError("SMTP_FROM (or SMTP_USER) must be configured")

    base_reset_url = _build_frontend_url("RESET_PASSWORD_PATH")
    joiner = "&" if "?" in base_reset_url else "?"
    reset_url = f"{base_reset_url}{joiner}token={reset_token}"
    support_email = os.getenv("SUPPORT_EMAIL", sender)

    context = {
        "recipient_name": recipient_name,
        "reset_url": reset_url,
        "support_email": support_email,
    }

    html_template = _load_template("reset.html")
    text_template = _load_template("reset.txt")

    html_body = html_template.safe_substitute(context)
    text_body = text_template.safe_substitute(context)

    message = EmailMessage()
    message["Subject"] = "Password Reset"
    message["From"] = sender
    message["To"] = to_email
    message.set_content(text_body)
    message.add_alternative(html_body, subtype="html")

    with smtplib.SMTP(config["host"], config["port"], timeout=config["timeout"]) as server:
        if config["use_tls"]:
            server.starttls()
        if config["user"] and config["password"]:
            server.login(config["user"], config["password"])
        server.send_message(message)
