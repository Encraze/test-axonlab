def test_health_reports_status(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "openai_configured" in body
    assert "speech_configured" in body
