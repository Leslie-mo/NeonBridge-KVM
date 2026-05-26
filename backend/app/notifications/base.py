import time
from abc import ABC, abstractmethod

from backend.app.config import Settings


class NotificationRateLimiter:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.sent_at: list[float] = []

    def allow(self) -> bool:
        now = time.time()
        self.sent_at = [item for item in self.sent_at if now - item < 3600]
        if len(self.sent_at) >= self.settings.max_notifications_per_hour:
            return False
        self.sent_at.append(now)
        return True


class NotificationProvider(ABC):
    @abstractmethod
    async def send(self, message: dict) -> dict:
        raise NotImplementedError
