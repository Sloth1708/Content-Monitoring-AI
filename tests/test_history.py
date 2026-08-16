from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_history_logging_and_endpoints():
    # 1. Clear history to start clean
    del_res = client.delete("/v1/history")
    assert del_res.status_code == 200
    assert del_res.json()["success"] is True

    # 2. Trigger an API endpoint (e.g. GET /health)
    h_res = client.get("/health")
    assert h_res.status_code == 200

    # 3. Retrieve history
    hist_res = client.get("/v1/history")
    assert hist_res.status_code == 200
    hist_data = hist_res.json()
    assert hist_data["success"] is True
    assert hist_data["total"] >= 1
    assert len(hist_data["history"]) >= 1

    latest_entry = hist_data["history"][0]
    assert latest_entry["endpoint"] == "/health"
    assert latest_entry["status_code"] == 200

    # 4. Retrieve stats
    stats_res = client.get("/v1/history/stats")
    assert stats_res.status_code == 200
    stats_data = stats_res.json()
    assert stats_data["success"] is True
    assert stats_data["stats"]["total_requests"] >= 1
    assert stats_data["stats"]["successful_requests"] >= 1
