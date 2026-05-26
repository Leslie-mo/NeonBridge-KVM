import asyncio

from backend.app.config import settings
from backend.app.notifications.base import NotificationRateLimiter
from backend.app.notifications.mock import MockNotificationProvider


def test_mock_notification_records_message():
    provider = MockNotificationProvider()
    result = asyncio.run(provider.send({"summary": "test"}))
    assert result["sent"] is True
    assert provider.messages[0]["summary"] == "test"


def test_notification_rate_limiter_allows_initial_send():
    limiter = NotificationRateLimiter(settings)
    assert limiter.allow() is True
