import smtplib
from email.message import EmailMessage

from .base import NotificationProvider


class EmailNotificationProvider(NotificationProvider):
    def __init__(self, host: str, port: int, username: str, password: str, to_addr: str):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.to_addr = to_addr

    async def send(self, message: dict) -> dict:
        email = EmailMessage()
        email["Subject"] = f"Remote Pi KVM: {message.get('status', 'status')}"
        email["From"] = self.username
        email["To"] = self.to_addr
        email.set_content(
            "\n".join(
                [
                    f"Status: {message.get('status')}",
                    f"Summary: {message.get('summary')}",
                    f"Risk: {message.get('risk_level')}",
                    f"Action: {message.get('proposed_action')}",
                    f"Approve: {message.get('approval_link')}",
                ]
            )
        )
        with smtplib.SMTP(self.host, self.port) as smtp:
            smtp.starttls()
            if self.username and self.password:
                smtp.login(self.username, self.password)
            smtp.send_message(email)
        return {"provider": "email", "sent": True}
