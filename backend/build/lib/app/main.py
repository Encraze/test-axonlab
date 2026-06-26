import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api import session as session_router
from app.api import speech as speech_router
from app.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Voice Assistant for CRM Documentation")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_list,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    def health() -> dict:
        return {
            "status": "ok",
            "openai_configured": settings.openai_configured,
            "speech_configured": settings.speech_configured,
        }

    app.include_router(session_router.router)
    app.include_router(speech_router.router)

    static_dir = settings.static_dir
    if static_dir and os.path.isdir(static_dir):
        assets = os.path.join(static_dir, "assets")
        if os.path.isdir(assets):
            app.mount("/assets", StaticFiles(directory=assets), name="assets")
        index = os.path.join(static_dir, "index.html")

        @app.get("/{full_path:path}")
        def spa(full_path: str):
            if full_path.startswith("api"):
                raise HTTPException(404)
            return FileResponse(index)

    return app


app = create_app()
