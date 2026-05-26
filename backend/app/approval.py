from datetime import datetime, timezone
from uuid import uuid4

from .audit import AuditLog
from .websocket_input import KVMInput


class ApprovalStore:
    def __init__(self, audit: AuditLog, kvm_input: KVMInput):
        self.audit = audit
        self.kvm_input = kvm_input
        self.tasks: dict[str, dict] = {}

    def create(self, ai_output: dict) -> dict:
        task_id = str(uuid4())
        task = {
            "id": task_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "status": "pending",
            "ai_output": ai_output,
            "execution_log": [],
        }
        self.tasks[task_id] = task
        self.audit.record("approval_created", {"task_id": task_id, "risk_level": self._risk(task)})
        return task

    def list(self) -> list[dict]:
        return list(reversed(self.tasks.values()))

    def get(self, task_id: str) -> dict:
        if task_id not in self.tasks:
            raise KeyError("Approval task not found")
        return self.tasks[task_id]

    def approve(self, task_id: str, actor: str = "user") -> dict:
        task = self.get(task_id)
        task["status"] = "approved"
        self.audit.record("approval_approved", {"task_id": task_id}, actor)
        return task

    def reject(self, task_id: str, actor: str = "user") -> dict:
        task = self.get(task_id)
        task["status"] = "rejected"
        self.audit.record("approval_rejected", {"task_id": task_id}, actor)
        return task

    def dry_run(self, task_id: str, actor: str = "user") -> dict:
        return self._execute(task_id, actor=actor, dry_run=True)

    def execute(self, task_id: str, actor: str = "user") -> dict:
        task = self.get(task_id)
        if task["status"] != "approved":
            raise PermissionError("Task must be approved by a user before execution")
        result = self._execute(task_id, actor=actor, dry_run=False)
        task["status"] = "executed"
        return result

    def _execute(self, task_id: str, actor: str, dry_run: bool) -> dict:
        task = self.get(task_id)
        steps = task["ai_output"]["recommended_next_action"].get("proposed_steps", [])
        results = []
        for step in steps:
            results.append(self.kvm_input.execute_event(step, actor=actor, dry_run=dry_run))
        task["execution_log"].append({"dry_run": dry_run, "results": results})
        self.audit.record("approval_dry_run" if dry_run else "approval_execute", {"task_id": task_id}, actor)
        return task

    def _risk(self, task: dict) -> str:
        return task["ai_output"]["recommended_next_action"].get("risk_level", "unknown")
