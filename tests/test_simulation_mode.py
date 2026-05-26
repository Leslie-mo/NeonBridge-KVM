from .conftest import auth_client


def test_simulation_state_and_scenario_switch():
    client = auth_client()
    state = client.get("/api/simulator/state").json()
    assert state["mode"] == "simulation"

    response = client.post("/api/simulator/scenario", json={"scenario": "error_dialog"})
    assert response.status_code == 200
    assert response.json()["scenario"] == "error_dialog"


def test_ai_analyze_creates_approval_task():
    client = auth_client()
    response = client.post("/api/ai/analyze-now")
    assert response.status_code == 200
    body = response.json()
    assert body["analysis"]["recommended_next_action"]["requires_user_approval"] is True
    assert body["approval_task"]["status"] == "pending"
