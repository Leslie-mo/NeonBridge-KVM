from datetime import datetime, timezone
from threading import Lock
from typing import Any

from .config import Settings


class AuditLog:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._events: list[dict[str, Any]] = []
        self._lock = Lock()

    def record(self, event_type: str, detail: dict[str, Any] | None = None, actor: str = "system") -> None:
        if not self.settings.enable_audit_log:
            return
        redacted = self._redact(detail or {})
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "actor": actor,
            "event_type": event_type,
            "detail": redacted,
        }
        with self._lock:
            self._events.append(entry)
            self._events = self._events[-500:]

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(reversed(self._events))

    def _redact(self, detail: dict[str, Any]) -> dict[str, Any]:
        blocked = {"password", "token", "secret", "api_key", "authorization", "text"}
        clean: dict[str, Any] = {}
        for key, value in detail.items():
            clean[key] = "[redacted]" if key.lower() in blocked else value
        return clean
