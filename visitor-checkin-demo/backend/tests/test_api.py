from fastapi.testclient import TestClient
from app.main import app

def test_demo_api():
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        visitor = client.get("/api/visitors/search", params={"email": "john.smith@example.com"})
        assert visitor.status_code == 200
        assert visitor.json()["full_name"] == "John Smith"
        assert len(client.get("/api/hosts").json()) == 4
        # The hosted Docker service serves React and the API from one origin.
        assert client.get("/").status_code == 200
