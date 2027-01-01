"""ERNESTO — Human-controlled repair API."""

from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    model_validator
)

from ernesto_hybrid_repair import HybridRepairEngine


class RepairResponse(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    segment_id: str
    source: str
    original_target: str
    final_translation: str
    language: str

    proposal: str | None

    status: Literal[
        "no_supported_proposal",
        "rejected",
        "proposed"
    ]

    validation: list[str]

    review_required: Literal[True]

    similarity_before: float | None
    similarity_after: float | None

    @model_validator(mode="after")
    def preserve_original(self):

        if self.final_translation != self.original_target:
            raise ValueError(
                "Automatic translation replacement prohibited"
            )

        if self.status == "proposed":

            if not self.proposal:
                raise ValueError("Missing proposal")

            if self.proposal == self.original_target:
                raise ValueError("Unchanged proposal")

        if self.status == "no_supported_proposal":
            if self.proposal is not None:
                raise ValueError("Unexpected proposal")

        return self


def evaluate_repair(segment, pipeline):

    engine = HybridRepairEngine(pipeline)

    result = engine.assess(
        segment.segment_id,
        segment.source,
        segment.target,
        segment.language
    )

    if result["original_target"] != segment.target:
        raise ValueError("Original target integrity violation")

    return RepairResponse.model_validate(result)
