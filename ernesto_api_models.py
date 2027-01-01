"""ERNESTO — REST API data contracts."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SegmentRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    segment_id: str = Field(
        min_length=1,
        max_length=128
    )

    source: str = Field(
        min_length=1,
        max_length=5000
    )

    target: str = Field(
        min_length=1,
        max_length=5000
    )

    language: Literal["tr", "de", "fr", "es", "it"]

    @field_validator("segment_id", "source", "target")
    @classmethod
    def reject_blank(cls, value):

        if not value.strip():
            raise ValueError("Blank values are not allowed")

        return value


class BatchRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    segments: list[SegmentRequest] = Field(
        min_length=1,
        max_length=100
    )

    @field_validator("segments")
    @classmethod
    def unique_ids(cls, segments):

        ids = [item.segment_id for item in segments]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate segment IDs")

        return segments


class AnalysisResponse(BaseModel):

    segment_id: str
    language: str
    issue_candidates: int
    review_required: bool
    confirmed_errors: int | None = None
    issues: list[dict]


class BatchResponse(BaseModel):

    segments: int
    issue_candidates: int
    flagged_segments: int
    confirmed_errors: int | None = None
    results: list[AnalysisResponse]

