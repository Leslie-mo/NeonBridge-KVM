from pathlib import Path
from typing import Any


class KeyboardHID:
    def __init__(self, device: str):
        self.device = Path(device)

    def send(self, event: dict[str, Any]) -> None:
        # Minimal placeholder for real HID gadget output. Production deployments
        # should map browser key names to USB HID reports for their keyboard layout.
        with self.device.open("ab", buffering=0) as hid:
            hid.write(bytes([0, 0, 0, 0, 0, 0, 0, 0]))
