import httpx
from fastapi import APIRouter, HTTPException

from app.config import get_settings

router = APIRouter(prefix="/api/speech", tags=["speech"])


@router.get("/token")
def token() -> dict:
    settings = get_settings()
    if not settings.speech_configured:
        raise HTTPException(503, "Azure Speech is not configured")
    region = settings.azure_speech_region
    url = f"https://{region}.api.cognitive.microsoft.com/sts/v1.0/issueToken"
    resp = httpx.post(
        url,
        headers={"Ocp-Apim-Subscription-Key": settings.azure_speech_key},
        timeout=10,
    )
    if resp.status_code != 200:
        raise HTTPException(502, "failed to mint speech token")
    return {"token": resp.text, "region": region}
