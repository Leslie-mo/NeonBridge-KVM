from pathlib import Path
from typing import Any


class MouseHID:
    def __init__(self, device: str):
        self.device = Path(device)

    def send(self, event: dict[str, Any]) -> None:
        dx = int(event.get("payload", {}).get("dx", 0))
        dy = int(event.get("payload", {}).get("dy", 0))
        buttons = int(event.get("payload", {}).get("buttons", 0))
        report = bytes([buttons & 0xFF, dx & 0xFF, dy & 0xFF, 0])
        with self.device.open("ab", buffering=0) as hid:
            hid.write(report)
