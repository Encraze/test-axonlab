from __future__ import annotations

import uuid
from dataclasses import dataclass, field

from app.dialog.state_machine import first_slot


@dataclass
class Session:
    id: str
    transcripts: dict[str, str] = field(default_factory=dict)
    current_slot: str | None = None
    xml: str | None = None


SESSIONS: dict[str, Session] = {}


def create() -> Session:
    sid = uuid.uuid4().hex
    s = Session(id=sid, current_slot=first_slot())
    SESSIONS[sid] = s
    return s


def get(sid: str) -> Session | None:
    return SESSIONS.get(sid)
