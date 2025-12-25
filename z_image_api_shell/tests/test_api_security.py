from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_unauthorized_access():
    """Verify that requests without JWT are blocked."""
    response = client.post("/v1/generate", json={})
    assert response.status_code == 401

def test_malformed_request():
    """Verify that Pydantic blocks invalid image URLs."""
    headers = {"Authorization": "Bearer VALID_TOKEN_HERE"}
    payload = {
        "face_url": "not-a-url",
        "prompt": "short"
    }
    response = client.post("/v1/generate", json=payload, headers=headers)
    assert response.status_code == 422 # Unprocessable Entity