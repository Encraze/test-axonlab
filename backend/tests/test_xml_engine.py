from lxml import etree

from app.models import Attendee, FollowUpAction, VisitDocumentation
from app.xmlgen import engine

EXISTING = engine.load_existing_entry()

DOC = VisitDocumentation(
    attendee=Attendee(name="Dr. Anna Meier", role="Head of Lab", institution="Praxis Zentrum Bern"),
    discussion_summary="Discussed the new hematology analyzer, throughput concerns, and 3-year pricing.",
    topics=["hematology analyzer", "throughput concern", "3-year pricing"],
    follow_up_actions=[
        FollowUpAction(type="send_quote", detail="Send 3-year quote this week"),
        FollowUpAction(type="demo", detail="Schedule demo next month"),
    ],
    assessment="positive",
    raw_transcripts={"attendee": "Dr Anna Meier head of lab Praxis Zentrum Bern"},
)


def _tree(xml: str):
    return etree.fromstring(xml.encode())


def test_output_is_well_formed():
    out = engine.render(EXISTING, DOC, "2026-06-26T10:20:00+02:00")
    _tree(out)  # raises if malformed


def test_appends_single_visit_documentation_block():
    out = engine.render(EXISTING, DOC, "2026-06-26T10:20:00+02:00")
    t = _tree(out)
    blocks = t.findall("visit_documentation")
    assert len(blocks) == 1
    vd = blocks[0]
    assert vd.findtext("attendee/name") == "Dr. Anna Meier"
    assert vd.findtext("attendee/role") == "Head of Lab"
    assert [e.text for e in vd.findall("topics/topic")] == DOC.topics
    actions = vd.findall("follow_up_actions/action")
    assert actions[0].get("type") == "send_quote"
    assert vd.findtext("assessment") == "positive"
    assert vd.findtext("metadata/source") == "voice_assistant"
    assert vd.findtext("metadata/language") == "en-US"


def test_fills_empty_contact_person_name_and_notes():
    out = engine.render(EXISTING, DOC, "2026-06-26T10:20:00+02:00")
    t = _tree(out)
    assert t.findtext("contact_person/name") == "Dr. Anna Meier"
    assert "{{" not in t.findtext("notes")
    assert len(t.findtext("notes")) > 0


def test_never_modifies_populated_nodes():
    out = engine.render(EXISTING, DOC, "2026-06-26T10:20:00+02:00")
    t = _tree(out)
    assert t.findtext("title") == "Follow-up visit — Praxis Zentrum Bern"
    assert t.findtext("responsible/name") == "Thomas Keller"
    assert t.findtext("customer/customer_address_number") == "CUST-558031"
    assert t.findtext("appointment/type") == "onsite"
    assert t.findtext("created_at") == "2026-06-20T14:02:00+02:00"


def test_does_not_overwrite_already_populated_contact_name():
    populated = EXISTING.replace("{{contact_person.name}}", "Existing Person")
    out = engine.render(populated, DOC, "2026-06-26T10:20:00+02:00")
    t = _tree(out)
    # Populated contact name must be preserved (not overwritten by attendee name).
    assert t.findtext("contact_person/name") == "Existing Person"


def test_empty_placeholder_detection():
    assert engine.is_empty_or_placeholder("{{x}}")
    assert engine.is_empty_or_placeholder("")
    assert engine.is_empty_or_placeholder("   ")
    assert not engine.is_empty_or_placeholder("real value")
