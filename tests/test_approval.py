from backend.app.approval import ApprovalStore
from backend.app.audit import AuditLog
from backend.app.config import settings
from backend.app.hid.virtual_hid import VirtualHID
from backend.app.websocket_input import KVMInput


def sample_ai_output():
    return {
        "status": "warning",
        "summary": "confirm",
        "observations": ["dialog"],
        "recommended_next_action": {
            "type": "kvm_input_sequence",
            "description": "press enter",
            "risk_level": "medium",
            "requires_user_approval": True,
            "proposed_steps": [{"type": "key", "description": "enter", "payload": {"key": "Enter"}}],
        },
    }


def test_approval_requires_approve_before_execute():
    audit = AuditLog(settings)
    virtual_hid = VirtualHID()
    kvm = KVMInput(settings, audit, virtual_hid)
    store = ApprovalStore(audit, kvm)
    task = store.create(sample_ai_output())

    try:
        store.execute(task["id"])
        assert False
    except PermissionError:
        pass

    store.approve(task["id"])
    executed = store.execute(task["id"])
    assert executed["status"] == "executed"
    assert virtual_hid.list()[0]["event"]["type"] == "key"
