import httpx

from .base import NotificationProvider


class SmsWebhookNotificationProvider(NotificationProvider):
    def __init__(self, url: str, to_number: str):
        self.url = url
        self.to_number = to_number

    async def send(self, message: dict) -> dict:
        text = (
            f"NeonBridge KVM {message.get('status')}: {message.get('summary')} "
            f"Risk: {message.get('risk_level')}. Approve: {message.get('approval_link')}"
        )
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(self.url, json={"to": self.to_number, "message": text, "source": "neonbridge-kvm"})
            response.raise_for_status()
        return {"provider": "sms", "sent": True, "status_code": response.status_code}
