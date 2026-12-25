"""Fernhollow Assist API: a small FastAPI app with a chat page.

Endpoints
- GET  /            chat page
- GET  /health      liveness and the active profile (no secrets)
- POST /api/chat    {"question": "..."} -> answer with citations
"""

from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from fernhollow import __version__
from fernhollow.config import Settings
from fernhollow.factory import build_service
from fernhollow.ingest import ingest
from fernhollow.models import ModelError
from fernhollow.rag import QuestionError, RagService

STATIC = Path(__file__).parent / "static"
log = logging.getLogger("fernhollow.api")


def configure_telemetry() -> None:
    """Send traces, logs and metrics to Application Insights when it is configured."""
    if not os.environ.get("APPLICATIONINSIGHTS_CONNECTION_STRING"):
        return
    try:
        from azure.monitor.opentelemetry import configure_azure_monitor
    except ImportError:  # optional in local and test runs
        log.warning("azure-monitor-opentelemetry is not installed; telemetry is off")
        return
    configure_azure_monitor(logger_name="fernhollow")


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=4000)


class CitationOut(BaseModel):
    number: int
    title: str
    source: str
    section: str


class ChatResponse(BaseModel):
    answer: str
    citations: list[CitationOut]
    model: str
    latency_ms: int


def create_app(settings: Settings | None = None, service: RagService | None = None) -> FastAPI:
    settings = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        configure_telemetry()
        app.state.service = service or build_service(settings)
        if settings.ingest_on_startup:
            svc: RagService = app.state.service
            try:
                if svc.retriever.count() == 0:
                    report = ingest(
                        settings.data_dir,
                        svc.embedder,
                        svc.retriever,
                        chunk_max_chars=settings.chunk_max_chars,
                        chunk_overlap=settings.chunk_overlap,
                    )
                    log.info("Indexed %s chunks on startup", report.chunks)
            except Exception:  # keep serving; /health shows the app is up
                log.exception("Ingestion on startup failed")
        yield

    app = FastAPI(title="Fernhollow Assist", version=__version__, lifespan=lifespan)
    app.state.settings = settings

    @app.get("/health")
    def health() -> dict:
        return {
            "status": "ok",
            "version": __version__,
            "profile": settings.profile,
            "llm_provider": settings.llm_provider,
            "search_provider": settings.search_provider,
        }

    @app.post("/api/chat", response_model=ChatResponse)
    def chat(request: ChatRequest) -> ChatResponse:
        svc: RagService = app.state.service
        try:
            answer = svc.answer(request.question)
        except QuestionError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err
        except ModelError as err:
            log.error("Model call failed: %s", err)
            status = 429 if err.status_code == 429 else 502
            raise HTTPException(
                status_code=status, detail="The model is busy or unavailable."
            ) from err
        log.info(
            "chat answered",
            extra={"latency_ms": answer.latency_ms, "citations": len(answer.citations)},
        )
        return ChatResponse(
            answer=answer.text,
            citations=[CitationOut(**c.__dict__) for c in answer.citations],
            model=answer.model,
            latency_ms=answer.latency_ms,
        )

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(STATIC / "index.html")

    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app


app = create_app()
