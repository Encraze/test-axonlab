from typing import Protocol

from app.models import VisitDocumentation

SYSTEM_PROMPT = (
    "You extract structured CRM documentation from a sales representative's spoken "
    "notes after a customer visit to a medical practice, hospital, or laboratory. "
    "Return only the structured fields. Write the discussion_summary as a concise, "
    "professional English paragraph. Split distinct subjects into separate topics. "
    "Map each agreed action to one of: send_quote, call_back, demo, no_follow_up, other. "
    "If something was not mentioned, leave it null or empty. Do not invent facts."
)


def build_messages(transcripts: dict[str, str]) -> list[dict]:
    lines = [f"[{slot}] {text}" for slot, text in transcripts.items() if text.strip()]
    user = "Spoken notes from the visit:\n" + "\n".join(lines)
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]


class LLMClient(Protocol):
    def extract(self, transcripts: dict[str, str]) -> VisitDocumentation: ...
