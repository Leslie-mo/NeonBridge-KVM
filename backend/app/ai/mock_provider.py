from .provider import AIProvider


class MockAIProvider(AIProvider):
    async def analyze(self, screen_state: dict) -> dict:
        scenario = screen_state.get("scenario", "normal_desktop")
        if scenario == "waiting_for_confirmation":
            action = {
                "type": "kvm_input_sequence",
                "description": "Press Enter to accept the visible confirmation if you agree.",
                "risk_level": "medium",
                "requires_user_approval": True,
                "proposed_steps": [{"type": "key", "description": "Press Enter", "payload": {"key": "Enter"}}],
            }
            status = "warning"
        elif scenario == "error_dialog":
            action = {
                "type": "notify_only",
                "description": "Notify the operator that an error dialog is visible.",
                "risk_level": "low",
                "requires_user_approval": True,
                "proposed_steps": [],
            }
            status = "critical"
        elif scenario == "login_screen":
            action = {
                "type": "none",
                "description": "No automated credential entry is recommended.",
                "risk_level": "high",
                "requires_user_approval": True,
                "proposed_steps": [],
            }
            status = "warning"
        else:
            action = {
                "type": "notify_only",
                "description": "Record the current state and continue observing.",
                "risk_level": "low",
                "requires_user_approval": True,
                "proposed_steps": [],
            }
            status = screen_state.get("status", "normal")

        return {
            "status": status,
            "summary": screen_state.get("body", "Simulation screen observed."),
            "observations": [screen_state.get("title", "Virtual screen"), screen_state.get("body", "")],
            "recommended_next_action": action,
        }
