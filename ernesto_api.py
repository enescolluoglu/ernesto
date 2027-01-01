"""ERNESTO — Localization Quality Intelligence API."""

from threading import Lock

from fastapi import FastAPI, HTTPException

from ernesto_config import load_config
from ernesto_hybrid import HybridPipeline

from ernesto_api_models import (
    SegmentRequest,
    BatchRequest,
    AnalysisResponse,
    BatchResponse
)


VERSION = "0.8.4-dev"

app = FastAPI(
    title="ERNESTO",
    description=(
        "Explainable multilingual localization quality "
        "assurance with human-in-the-loop review."
    ),
    version=VERSION,
    license_info={
        "name": "MIT"
    }
)

config = load_config()

_pipeline = None
_initialization_lock = Lock()
_inference_lock = Lock()


def get_pipeline():

    global _pipeline

    with _initialization_lock:

        if _pipeline is None:
            _pipeline = HybridPipeline(config)

    return _pipeline


def validate_language(segment):

    if segment.language not in config["supported_languages"]:

        raise HTTPException(
            status_code=422,
            detail="Language disabled in configuration"
        )


def analyze_segment(segment, pipeline):

    issues = pipeline.assess(
        segment.segment_id,
        segment.source,
        segment.target,
        segment.language
    )

    return AnalysisResponse(
        segment_id=segment.segment_id,
        language=segment.language,
        issue_candidates=len(issues),
        review_required=bool(issues),
        confirmed_errors=None,
        issues=[
            issue.to_dict()
            for issue in issues
        ]
    )


@app.get("/health", tags=["System"])
def health():

    return {
        "project": "ERNESTO",
        "version": app.version,
        "status": "ok",
        "pipeline_initialized": _pipeline is not None
    }


@app.get("/v1/capabilities", tags=["System"])
def capabilities():

    return {
        "source_language": config["source_language"],
        "target_languages": config["supported_languages"],
        "domain": config["domain"],
        "engines": {
            **config["engines"],
            "polarity": True,
            "neural": True
        },
        "human_approval_required": True,
        "automatic_repair": False,
        "max_batch_size": 100,
        "max_text_length": 5000
    }


@app.post(
    "/v1/analyze",
    response_model=AnalysisResponse,
    tags=["Quality Assurance"]
)
def analyze(segment: SegmentRequest):

    validate_language(segment)

    pipeline = get_pipeline()

    with _inference_lock:

        return analyze_segment(segment, pipeline)


@app.post(
    "/v1/analyze/batch",
    response_model=BatchResponse,
    tags=["Quality Assurance"]
)
def analyze_batch(request: BatchRequest):

    for segment in request.segments:
        validate_language(segment)

    pipeline = get_pipeline()

    results = []

    with _inference_lock:

        for segment in request.segments:

            results.append(
                analyze_segment(segment, pipeline)
            )

    return BatchResponse(
        segments=len(results),
        issue_candidates=sum(
            result.issue_candidates
            for result in results
        ),
        flagged_segments=sum(
            result.review_required
            for result in results
        ),
        confirmed_errors=None,
        results=results
    )



from ernesto_api_repair import (
    RepairResponse,
    evaluate_repair
)


@app.post(
    "/v1/repair",
    response_model=RepairResponse,
    tags=["Translation Repair"],
    summary="Generate a controlled repair proposal"
)
def repair(segment: SegmentRequest):

    validate_language(segment)

    pipeline = get_pipeline()

    with _inference_lock:

        return evaluate_repair(
            segment,
            pipeline
        )

from ernesto_api_review import make_router
app.include_router(make_router(get_pipeline, _inference_lock, validate_language))
