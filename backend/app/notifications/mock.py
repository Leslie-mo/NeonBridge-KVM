from .base import NotificationProvider


class MockNotificationProvider(NotificationProvider):
    def __init__(self) -> None:
        self.messages: list[dict] = []

    async def send(self, message: dict) -> dict:
        self.messages.append(message)
        return {"provider": "mock", "sent": True, "message": message}
