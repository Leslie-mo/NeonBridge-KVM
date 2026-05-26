import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


def _bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    app_mode: str = os.getenv("APP_MODE", "simulation")
    app_username: str = os.getenv("APP_USERNAME", "admin")
    app_password_hash: str = os.getenv("APP_PASSWORD_HASH", "")
    host: str = os.getenv("HOST", "127.0.0.1")
    port: int = _int("PORT", 8000)
    public_base_url: str = os.getenv("PUBLIC_BASE_URL", "http://localhost:8000")
    session_secret: str = os.getenv("SESSION_SECRET", "change-me-local-dev-only")

    video_device: str = os.getenv("VIDEO_DEVICE", "/dev/video0")
    keyboard_hid_device: str = os.getenv("KEYBOARD_HID_DEVICE", "/dev/hidg0")
    mouse_hid_device: str = os.getenv("MOUSE_HID_DEVICE", "/dev/hidg1")

    ai_enabled: bool = _bool("AI_ENABLED", False)
    ai_provider: str = os.getenv("AI_PROVIDER", "mock")
    ai_model: str = os.getenv("AI_MODEL", "")
    ai_api_key: str = os.getenv("AI_API_KEY", "")
    ai_base_url: str = os.getenv("AI_BASE_URL", "")
    ai_require_approval: bool = _bool("AI_REQUIRE_APPROVAL", True)
    ai_allow_screenshot_analysis: bool = _bool("AI_ALLOW_SCREENSHOT_ANALYSIS", False)
    ai_background_monitor_enabled: bool = _bool("AI_BACKGROUND_MONITOR_ENABLED", False)
    ai_monitor_interval_seconds: int = _int("AI_MONITOR_INTERVAL_SECONDS", 300)
    ai_notify_only_when_no_clients: bool = _bool("AI_NOTIFY_ONLY_WHEN_NO_CLIENTS", True)

    notifications_enabled: bool = _bool("NOTIFICATIONS_ENABLED", False)
    notification_provider: str = os.getenv("NOTIFICATION_PROVIDER", "mock")
    webhook_url: str = os.getenv("WEBHOOK_URL", "")
    discord_webhook_url: str = os.getenv("DISCORD_WEBHOOK_URL", "")
    wechat_webhook_url: str = os.getenv("WECHAT_WEBHOOK_URL", "")
    sms_webhook_url: str = os.getenv("SMS_WEBHOOK_URL", "")
    sms_to: str = os.getenv("SMS_TO", "")
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    telegram_chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "")
    smtp_host: str = os.getenv("SMTP_HOST", "")
    smtp_port: int = _int("SMTP_PORT", 587)
    smtp_username: str = os.getenv("SMTP_USERNAME", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")
    smtp_to: str = os.getenv("SMTP_TO", "")

    max_notifications_per_hour: int = _int("MAX_NOTIFICATIONS_PER_HOUR", 10)
    enable_audit_log: bool = _bool("ENABLE_AUDIT_LOG", True)
    data_dir: Path = Path(os.getenv("DATA_DIR", "data"))


settings = Settings()
