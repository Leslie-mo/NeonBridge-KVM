ALLOWED_ACTION_TYPES = {"none", "notify_only", "request_user_approval", "kvm_input_sequence"}
ALLOWED_STEP_TYPES = {"key", "mouse", "wait", "text"}
ALLOWED_STATUS = {"normal", "warning", "critical", "unknown"}
ALLOWED_RISK = {"low", "medium", "high"}


def validate_ai_output(data: dict) -> dict:
    if data.get("status") not in ALLOWED_STATUS:
        data["status"] = "unknown"
    action = data.setdefault("recommended_next_action", {})
    if action.get("type") not in ALLOWED_ACTION_TYPES:
        action["type"] = "none"
    if action.get("risk_level") not in ALLOWED_RISK:
        action["risk_level"] = "medium"
    action["requires_user_approval"] = True
    action.setdefault("description", "No action proposed")
    action.setdefault("proposed_steps", [])
    safe_steps = []
    for step in action["proposed_steps"]:
        if step.get("type") in ALLOWED_STEP_TYPES:
            safe_steps.append(
                {
                    "type": step["type"],
                    "description": step.get("description", ""),
                    "payload": step.get("payload", {}),
                }
            )
    action["proposed_steps"] = safe_steps
    data.setdefault("summary", "No summary available")
    data.setdefault("observations", [])
    return data
