import httpx

from .base import NotificationProvider


class TelegramNotificationProvider(NotificationProvider):
    def __init__(self, token: str, chat_id: str):
        self.token = token
        self.chat_id = chat_id

    async def send(self, message: dict) -> dict:
        text = "\n".join(
            [
                f"Status: {message.get('status')}",
                f"Summary: {message.get('summary')}",
                f"Risk: {message.get('risk_level')}",
                f"Action: {message.get('proposed_action')}",
                f"Approve: {message.get('approval_link')}",
            ]
        )
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(url, json={"chat_id": self.chat_id, "text": text})
            response.raise_for_status()
        return {"provider": "telegram", "sent": True}
