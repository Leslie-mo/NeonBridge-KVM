import httpx

from .base import NotificationProvider


class WeChatWebhookNotificationProvider(NotificationProvider):
    def __init__(self, url: str):
        self.url = url

    async def send(self, message: dict) -> dict:
        text = "\n".join(
            [
                "NeonBridge KVM alert",
                f"Status: {message.get('status')}",
                f"Summary: {message.get('summary')}",
                f"Risk: {message.get('risk_level')}",
                f"Action: {message.get('proposed_action')}",
                f"Approve: {message.get('approval_link')}",
            ]
        )
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(self.url, json={"msgtype": "text", "text": {"content": text}})
            response.raise_for_status()
        return {"provider": "wechat", "sent": True, "status_code": response.status_code}
