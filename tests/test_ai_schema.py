from backend.app.ai.safety import validate_ai_output


def test_ai_schema_forces_human_approval_and_filters_steps():
    data = validate_ai_output(
        {
            "status": "strange",
            "summary": "hello",
            "observations": [],
            "recommended_next_action": {
                "type": "kvm_input_sequence",
                "description": "test",
                "risk_level": "odd",
                "requires_user_approval": False,
                "proposed_steps": [
                    {"type": "key", "description": "enter", "payload": {"key": "Enter"}},
                    {"type": "unsupported", "payload": {}},
                ],
            },
        }
    )
    assert data["status"] == "unknown"
    assert data["recommended_next_action"]["requires_user_approval"] is True
    assert data["recommended_next_action"]["risk_level"] == "medium"
    assert len(data["recommended_next_action"]["proposed_steps"]) == 1
