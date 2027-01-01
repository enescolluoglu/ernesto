"""Local review sessions for ERNESTO. Run with one Uvicorn worker."""
import json
from pathlib import Path
from threading import Lock
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from ernesto_api_models import BatchRequest
from ernesto_issue_manager import enrich_report
from ernesto_persistence import load_session, save_session
from ernesto_storage import publish_review

ROOT = Path.home() / ".ernesto" / "reviews"
_guard = Lock()


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    finding_id: str = Field(pattern=r"^[0-9a-f]{64}$")
    expected_revision: int = Field(ge=0)
    reviewer: str = Field(min_length=1, max_length=100)
    decision: Literal["confirmed", "rejected", "deferred"]
    severity: Literal["critical", "major", "minor"] | None = None
    reason: str = Field(min_length=1, max_length=2000)


def restore(review_id):
    directory = ROOT / str(review_id)
    if not directory.is_dir():
        raise HTTPException(404, "Unknown review")
    try:
        report = json.loads((directory / "report.json").read_text(encoding="utf8"))
        return load_session(report, directory / "session.json")
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        raise HTTPException(500, "Review data unavailable or inconsistent") from None


def view(review_id, session):
    return dict(review_id=str(review_id), revision=len(session.history),
                **session.export())


def make_router(get_pipeline, inference_lock, validate_language):
    router = APIRouter(prefix="/v1/reviews", tags=["Human Review"])

    @router.post("", status_code=201)
    def create(batch: BatchRequest):
        for item in batch.segments:
            validate_language(item)
        rows = [dict(id=s.segment_id, source=s.source, after=s.target,
                     lang=s.language) for s in batch.segments]
        pipeline = get_pipeline()
        with inference_lock:
            report = enrich_report(pipeline.run(rows))
        review_id, session = publish_review(ROOT, report)
        return view(review_id, session)

    @router.get("/{review_id}")
    def read(review_id: UUID):
        return view(review_id, restore(review_id))

    @router.get("/{review_id}/summary")
    def summary(review_id: UUID):
        return restore(review_id).summary()

    @router.get("/{review_id}/history")
    def history(review_id: UUID):
        return restore(review_id).history

    @router.post("/{review_id}/decisions")
    def decide(review_id: UUID, body: Decision):
        with _guard:
            session = restore(review_id)
            if body.expected_revision != len(session.history):
                raise HTTPException(409, "Reload the review before submitting")
            if body.finding_id not in session.findings:
                raise HTTPException(404, "Unknown finding")
            try:
                event = session.decide(**body.model_dump(exclude={"expected_revision"}))
            except ValueError as exc:
                raise HTTPException(422, str(exc)) from None
            save_session(session, ROOT / str(review_id) / "session.json")
            return dict(event=event, revision=len(session.history),
                        summary=session.summary())
    return router
