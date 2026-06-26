from unittest.mock import MagicMock

import app.api.session as session_api
from app.models import Attendee, VisitDocumentation


def _fake_llm():
    m = MagicMock()
    m.extract.return_value = VisitDocumentation(
        attendee=Attendee(name="Dr. Meier", role="Head of Lab", institution="Praxis Bern"),
        discussion_summary="Discussed pricing.",
        topics=["pricing"],
        follow_up_actions=[],
        assessment="positive",
        raw_transcripts={},
    )
    return m


def test_full_session_flow(client, monkeypatch):
    monkeypatch.setattr(session_api, "get_llm_client", lambda s: _fake_llm())

    r = client.post("/api/session")
    assert r.status_code == 200
    sid = r.json()["session_id"]
    assert r.json()["slot"] == "attendee"
    assert r.json()["next_question"]

    rr = None
    for slot in ["attendee", "discussion", "follow_ups", "assessment"]:
        rr = client.post(
            f"/api/session/{sid}/turn",
            json={"slot": slot, "transcript": f"text for {slot}"},
        )
        assert rr.status_code == 200
    assert rr.json()["done"] is True

    fr = client.post(f"/api/session/{sid}/finalize")
    assert fr.status_code == 200
    body = fr.json()
    assert body["documentation"]["attendee"]["name"] == "Dr. Meier"
    assert "<visit_documentation>" in body["xml"]

    xr = client.get(f"/api/session/{sid}/xml")
    assert xr.status_code == 200
    assert "<contact_planning_entry>" in xr.text


def test_finalize_requires_openai_config(client, monkeypatch):
    def boom(s):
        raise RuntimeError("Azure OpenAI is not configured")

    monkeypatch.setattr(session_api, "get_llm_client", boom)
    sid = client.post("/api/session").json()["session_id"]
    client.post(f"/api/session/{sid}/turn", json={"slot": "attendee", "transcript": "x"})
    fr = client.post(f"/api/session/{sid}/finalize")
    assert fr.status_code == 503
