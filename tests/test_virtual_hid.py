from backend.app.hid.virtual_hid import VirtualHID


def test_virtual_hid_redacts_text_payload():
    hid = VirtualHID()
    hid.emit({"type": "text", "payload": {"text": "secret password"}})
    event = hid.list()[0]["event"]
    assert event["payload"]["text"] == "[redacted]"
    assert event["payload"]["length"] == len("secret password")
