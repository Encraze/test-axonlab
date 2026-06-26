SLOTS = ["attendee", "discussion", "follow_ups", "assessment"]
OPTIONAL_SLOTS = {"assessment"}

PROMPTS = {
    "attendee": (
        "Who did you meet with? Please say their name, their role, "
        "and the practice or institution."
    ),
    "discussion": "What did you discuss? You can mention several topics.",
    "follow_ups": (
        "What follow-up actions were agreed? For example: send a quote, "
        "call back, schedule a demo, or no follow-up."
    ),
    "assessment": (
        "Optionally, how would you assess the conversation: positive, neutral, "
        "or critical? You can skip this."
    ),
}


def first_slot() -> str:
    return SLOTS[0]


def next_slot(current: str) -> str | None:
    i = SLOTS.index(current)
    return SLOTS[i + 1] if i + 1 < len(SLOTS) else None


def prompt_for(slot: str) -> str:
    return PROMPTS[slot]
