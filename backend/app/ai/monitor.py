from backend.app.ai.mock_provider import MockAIProvider
from backend.app.ai.openai_provider import OpenAICompatibleProvider
from backend.app.ai.safety import validate_ai_output
from backend.app.approval import ApprovalStore
from backend.app.audit import AuditLog
from backend.app.config import Settings
from backend.app.notifications.base import NotificationRateLimiter


class AIMonitor:
    def __init__(
        self,
        settings: Settings,
        audit: AuditLog,
        approvals: ApprovalStore,
        notifier,
        rate_limiter: NotificationRateLimiter,
    ):
        self.settings = settings
        self.audit = audit
        self.approvals = approvals
        self.notifier = notifier
        self.rate_limiter = rate_limiter
        self.enabled = settings.ai_enabled
        self.last_output: dict | None = None

    def provider(self):
        if self.settings.ai_provider == "openai":
            return OpenAICompatibleProvider(
                api_key=self.settings.ai_api_key,
                base_url=self.settings.ai_base_url,
                model=self.settings.ai_model,
            )
        return MockAIProvider()

    def status(self) -> dict:
        return {
            "enabled": self.enabled,
            "provider": self.settings.ai_provider,
            "require_approval": True,
            "last_output": self.last_output,
        }

    async def analyze_now(self, screen_state: dict) -> dict:
        output = validate_ai_output(await self.provider().analyze(screen_state))
        self.last_output = output
        task = self.approvals.create(output)
        self.audit.record("ai_analysis", {"status": output["status"], "task_id": task["id"]})
        await self._notify(output, task["id"])
        return {"analysis": output, "approval_task": task}

    async def _notify(self, output: dict, task_id: str) -> None:
        if not self.settings.notifications_enabled or not self.rate_limiter.allow():
            return
        action = output["recommended_next_action"]
        message = {
            "status": output["status"],
            "summary": output["summary"],
            "risk_level": action.get("risk_level"),
            "proposed_action": action.get("description"),
            "approval_link": f"{self.settings.public_base_url}/#approvals/{task_id}",
        }
        await self.notifier.send(message)
