import httpx

from .base import NotificationProvider


class WebhookNotificationProvider(NotificationProvider):
    def __init__(self, url: str):
        self.url = url

    async def send(self, message: dict) -> dict:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(self.url, json=message)
            response.raise_for_status()
        return {"provider": "webhook", "sent": True, "status_code": response.status_code}
