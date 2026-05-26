from fastapi.testclient import TestClient

from backend.app.main import app


def test_login_sets_session_cookie():
    client = TestClient(app)
    response = client.post("/login", data={"username": "admin", "password": "admin"}, follow_redirects=False)
    assert response.status_code == 303
    assert "session" in response.cookies


def test_protected_api_requires_auth():
    client = TestClient(app)
    response = client.get("/api/mode")
    assert response.status_code == 401
