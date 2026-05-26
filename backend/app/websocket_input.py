from typing import Any

from .audit import AuditLog
from .config import Settings
from .hid.keyboard import KeyboardHID
from .hid.mouse import MouseHID
from .hid.virtual_hid import VirtualHID


class KVMInput:
    def __init__(self, settings: Settings, audit: AuditLog, virtual_hid: VirtualHID):
        self.settings = settings
        self.audit = audit
        self.virtual_hid = virtual_hid
        self.input_locked = False
        self.emergency_stopped = False
        self.keyboard = KeyboardHID(settings.keyboard_hid_device)
        self.mouse = MouseHID(settings.mouse_hid_device)

    def set_input_lock(self, locked: bool, actor: str = "user") -> dict:
        self.input_locked = locked
        self.audit.record("input_lock_changed", {"locked": locked}, actor)
        return self.status()

    def emergency_stop(self, actor: str = "user") -> dict:
        self.emergency_stopped = True
        self.input_locked = True
        self.audit.record("emergency_stop", {}, actor)
        return self.status()

    def reset_emergency_stop(self, actor: str = "user") -> dict:
        self.emergency_stopped = False
        self.audit.record("emergency_stop_reset", {}, actor)
        return self.status()

    def status(self) -> dict:
        return {"input_locked": self.input_locked, "emergency_stopped": self.emergency_stopped}

    def execute_event(self, event: dict[str, Any], actor: str = "user", dry_run: bool = False) -> dict:
        if self.emergency_stopped and not dry_run:
            raise RuntimeError("Emergency stop is active")
        if self.input_locked and not dry_run:
            raise RuntimeError("Input is locked")

        event_type = event.get("type")
        if event_type not in {"key", "mouse", "wait", "text"}:
            raise ValueError("Unsupported input event")

        if self.settings.app_mode == "simulation" or dry_run:
            entry = self.virtual_hid.emit(event, dry_run=dry_run)
        else:
            if event_type in {"key", "text"}:
                self.keyboard.send(event)
            elif event_type == "mouse":
                self.mouse.send(event)
            entry = {"event": {"type": event_type}, "dry_run": dry_run}

        self.audit.record("kvm_input", {"type": event_type, "dry_run": dry_run}, actor)
        return entry
