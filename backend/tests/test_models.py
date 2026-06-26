import pytest
from pydantic import ValidationError

from app.models import Attendee, FollowUpAction, VisitDocumentation


def test_visit_documentation_valid():
    doc = VisitDocumentation(
        attendee=Attendee(name="Dr. Meier", role="Head of Lab", institution="Praxis Bern"),
        discussion_summary="Discussed analyzer and pricing.",
        topics=["analyzer throughput", "3-year pricing"],
        follow_up_actions=[FollowUpAction(type="send_quote", detail="this week")],
        assessment="positive",
        raw_transcripts={"attendee": "Dr Meier head of lab praxis bern"},
    )
    assert doc.topics[0] == "analyzer throughput"


def test_follow_up_type_must_be_enum():
    with pytest.raises(ValidationError):
        FollowUpAction(type="invalid", detail=None)


def test_assessment_optional():
    doc = VisitDocumentation(
        attendee=Attendee(name=None, role=None, institution=None),
        discussion_summary="x",
        topics=[],
        follow_up_actions=[],
        assessment=None,
        raw_transcripts={},
    )
    assert doc.assessment is None
