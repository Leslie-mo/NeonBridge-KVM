import httpx

from .base import NotificationProvider


class DiscordWebhookNotificationProvider(NotificationProvider):
    def __init__(self, url: str):
        self.url = url

    async def send(self, message: dict) -> dict:
        payload = {
            "username": "NeonBridge KVM",
            "embeds": [
                {
                    "title": "KVM approval requested",
                    "description": message.get("summary", "No summary available"),
                    "color": self._color(message.get("risk_level")),
                    "fields": [
                        {"name": "Status", "value": str(message.get("status", "unknown")), "inline": True},
                        {"name": "Risk", "value": str(message.get("risk_level", "unknown")), "inline": True},
                        {"name": "Proposed action", "value": str(message.get("proposed_action", "None"))[:1024]},
                        {"name": "Approval link", "value": str(message.get("approval_link", "")) or "Unavailable"},
                    ],
                }
            ],
        }
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(self.url, json=payload)
            response.raise_for_status()
        return {"provider": "discord", "sent": True, "status_code": response.status_code}

    def _color(self, risk_level: str | None) -> int:
        if risk_level == "high":
            return 0xD92D20
        if risk_level == "medium":
            return 0xF79009
        return 0x12B76A
