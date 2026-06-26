from typing import Literal, Optional

from pydantic import BaseModel, Field

FollowUpType = Literal["send_quote", "call_back", "demo", "no_follow_up", "other"]
Assessment = Literal["positive", "neutral", "critical"]


class Attendee(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    institution: Optional[str] = None


class FollowUpAction(BaseModel):
    type: FollowUpType
    detail: Optional[str] = None


class LLMExtraction(BaseModel):
    """Shape the LLM returns. Excludes raw_transcripts (open dicts are not
    supported by Azure OpenAI strict structured outputs)."""

    attendee: Attendee
    discussion_summary: str = ""
    topics: list[str] = Field(default_factory=list)
    follow_up_actions: list[FollowUpAction] = Field(default_factory=list)
    assessment: Optional[Assessment] = None


class VisitDocumentation(LLMExtraction):
    """Full app-side model: LLM output enriched with the raw transcripts we
    captured (authoritative on our side, never produced by the model)."""

    raw_transcripts: dict[str, str] = Field(default_factory=dict)


# ---- API DTOs ----
class StartResponse(BaseModel):
    session_id: str
    next_question: str
    slot: str


class TurnRequest(BaseModel):
    slot: str
    transcript: str


class TurnResponse(BaseModel):
    next_question: Optional[str] = None
    slot: Optional[str] = None
    done: bool = False


class FinalizeResponse(BaseModel):
    documentation: VisitDocumentation
    xml: str
