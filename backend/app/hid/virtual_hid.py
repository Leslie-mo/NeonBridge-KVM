from datetime import datetime, timezone
from threading import Lock
from typing import Any


class VirtualHID:
    def __init__(self) -> None:
        self._events: list[dict[str, Any]] = []
        self._lock = Lock()

    def emit(self, event: dict[str, Any], dry_run: bool = False) -> dict[str, Any]:
        safe_event = self._sanitize(event)
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "dry_run": dry_run,
            "event": safe_event,
        }
        with self._lock:
            self._events.append(entry)
            self._events = self._events[-500:]
        return entry

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(reversed(self._events))

    def clear(self) -> None:
        with self._lock:
            self._events.clear()

    def _sanitize(self, event: dict[str, Any]) -> dict[str, Any]:
        clean = dict(event)
        if clean.get("type") == "text":
            clean["payload"] = {"text": "[redacted]", "length": len(str(clean.get("payload", {}).get("text", "")))}
        return clean
