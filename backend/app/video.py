import asyncio

from .config import Settings
from .simulator.virtual_screen import VirtualScreen


BOUNDARY = "frame"


class VideoService:
    def __init__(self, settings: Settings, screen: VirtualScreen):
        self.settings = settings
        self.screen = screen

    async def frames(self):
        if self.settings.app_mode == "simulation":
            while True:
                yield self._fake_jpeg_frame()
                await asyncio.sleep(1)
        else:
            # Lightweight fallback MJPEG source. For production quality, run a
            # capture pipeline such as ffmpeg/mjpg-streamer against VIDEO_DEVICE.
            while True:
                yield self._fake_jpeg_frame()
                await asyncio.sleep(1)

    def _fake_jpeg_frame(self) -> bytes:
        # 1x1 black JPEG, enough to keep /video.mjpg well-formed in local tests.
        return bytes.fromhex(
            "ffd8ffe000104a46494600010101006000600000ffdb00430003020203020203"
            "030303040304050805050404050a070706080c0a0c0c0b0a0b0b0d0e12100d0e11"
            "0e0b0b1016101113141515150c0f171816141812141514ffdb004301030404050405"
            "09050509140d0b0d1414141414141414141414141414141414141414141414141414"
            "141414141414141414141414141414141414141414141414ffc00011080001000103"
            "012200021101031101ffc40014000100000000000000000000000000000000000008"
            "ffc40014100100000000000000000000000000000000000000ffda000c03010002"
            "110311003f00b2c001ffd9"
        )
