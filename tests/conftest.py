from fastapi.testclient import TestClient

from backend.app.main import app


def login(client: TestClient) -> None:
    response = client.post("/login", data={"username": "admin", "password": "admin"}, follow_redirects=False)
    assert response.status_code == 303


def auth_client() -> TestClient:
    client = TestClient(app)
    login(client)
    return client
