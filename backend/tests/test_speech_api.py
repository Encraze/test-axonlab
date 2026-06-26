import httpx

import app.api.speech as speech_api
from app.config import Settings


def test_token_503_when_unconfigured(client, monkeypatch):
    monkeypatch.setattr(speech_api, "get_settings", lambda: Settings())
    r = client.get("/api/speech/token")
    assert r.status_code == 503


def test_token_returns_token(client, monkeypatch):
    monkeypatch.setattr(
        speech_api,
        "get_settings",
        lambda: Settings(azure_speech_key="k", azure_speech_region="switzerlandnorth"),
    )

    def fake_post(url, headers, timeout):
        assert "issueToken" in url
        return httpx.Response(200, text="FAKE.JWT.TOKEN")

    monkeypatch.setattr(speech_api.httpx, "post", fake_post)
    r = client.get("/api/speech/token")
    assert r.status_code == 200
    assert r.json() == {"token": "FAKE.JWT.TOKEN", "region": "switzerlandnorth"}
