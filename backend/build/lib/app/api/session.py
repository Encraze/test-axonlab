from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Response

from app import session_store
from app.ai.azure_openai import get_llm_client
from app.config import get_settings
from app.dialog.state_machine import next_slot, prompt_for
from app.models import FinalizeResponse, StartResponse, TurnRequest, TurnResponse
from app.xmlgen import engine

router = APIRouter(prefix="/api/session", tags=["session"])


@router.post("", response_model=StartResponse)
def start() -> StartResponse:
    s = session_store.create()
    return StartResponse(
        session_id=s.id,
        next_question=prompt_for(s.current_slot),
        slot=s.current_slot,
    )


@router.post("/{sid}/turn", response_model=TurnResponse)
def turn(sid: str, req: TurnRequest) -> TurnResponse:
    s = session_store.get(sid)
    if not s:
        raise HTTPException(404, "session not found")
    s.transcripts[req.slot] = req.transcript
    nxt = next_slot(req.slot)
    s.current_slot = nxt
    if nxt is None:
        return TurnResponse(done=True)
    return TurnResponse(next_question=prompt_for(nxt), slot=nxt, done=False)


@router.post("/{sid}/finalize", response_model=FinalizeResponse)
def finalize(sid: str) -> FinalizeResponse:
    s = session_store.get(sid)
    if not s:
        raise HTTPException(404, "session not found")
    try:
        llm = get_llm_client(get_settings())
    except RuntimeError as e:
        raise HTTPException(503, str(e))

    try:
        doc = llm.extract(s.transcripts)
    except Exception as e:  # one retry, then surface a clear error
        try:
            doc = llm.extract(s.transcripts)
        except Exception:
            raise HTTPException(502, f"extraction failed: {e}")

    generated_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    try:
        xml = engine.render(engine.load_existing_entry(), doc, generated_at)
    except engine.DiffGuardError as e:
        raise HTTPException(500, f"xml guard: {e}")

    s.xml = xml
    return FinalizeResponse(documentation=doc, xml=xml)


@router.get("/{sid}/xml")
def get_xml(sid: str) -> Response:
    s = session_store.get(sid)
    if not s or not s.xml:
        raise HTTPException(404, "no finalized xml")
    return Response(content=s.xml, media_type="application/xml")
