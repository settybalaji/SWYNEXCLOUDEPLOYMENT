import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
from app import app

def test_health():
    r = app.test_client().get("/health")
    assert r.status_code == 200 and r.get_json()["status"] == "ok"

def test_home():
    assert app.test_client().get("/").status_code == 200

def test_metrics():
    assert "requests_total" in app.test_client().get("/metrics").get_json()
