from fastapi.testclient import TestClient
from app.main import app

def test_health():
    r = TestClient(app).get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_dashboard():
    r = TestClient(app).get("/")
    assert r.status_code == 200
    assert "Research dashboard" in r.text
