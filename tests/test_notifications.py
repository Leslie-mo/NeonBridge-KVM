import asyncio

from backend.app.config import settings
from backend.app.notifications.base import NotificationRateLimiter
from backend.app.notifications.discord import DiscordWebhookNotificationProvider
from backend.app.notifications.mock import MockNotificationProvider
from backend.app.notifications.sms import SmsWebhookNotificationProvider
from backend.app.notifications.wechat import WeChatWebhookNotificationProvider


def test_mock_notification_records_message():
    provider = MockNotificationProvider()
    result = asyncio.run(provider.send({"summary": "test"}))
    assert result["sent"] is True
    assert provider.messages[0]["summary"] == "test"


def test_notification_rate_limiter_allows_initial_send():
    limiter = NotificationRateLimiter(settings)
    assert limiter.allow() is True


def test_wechat_provider_keeps_target_url():
    provider = WeChatWebhookNotificationProvider("https://example.com/wechat")
    assert provider.url == "https://example.com/wechat"


def test_sms_provider_keeps_target_and_number():
    provider = SmsWebhookNotificationProvider("https://example.com/sms", "+15551234567")
    assert provider.url == "https://example.com/sms"
    assert provider.to_number == "+15551234567"


def test_discord_provider_keeps_target_url_and_colors():
    provider = DiscordWebhookNotificationProvider("https://discord.com/api/webhooks/test")
    assert provider.url == "https://discord.com/api/webhooks/test"
    assert provider._color("high") == 0xD92D20
