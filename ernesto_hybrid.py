"""ERNESTO v0.7 — Unified hybrid quality pipeline."""

from collections import Counter

from ernesto_pipeline import QualityPipeline
from ernesto_polarity import assess_polarity
from ernesto_neural import NeuralSemanticEngine
from ernesto_v06 import QualityIssue


class HybridPipeline:

    def __init__(
        self,
        config,
        neural_engine=None,
        enable_polarity=True,
        enable_neural=True
    ):

        self.base = QualityPipeline(config)
        self.config = config
        self.enable_polarity = enable_polarity
        self.enable_neural = enable_neural

        self.neural = (
            neural_engine or NeuralSemanticEngine()
        ) if enable_neural else None

    def assess(self, segment_id, source, target, language):

        issues = self.base.assess(
            segment_id, source, target, language
        )

        if self.enable_polarity:

            for hit in assess_polarity(
                source, target, language
            ):

                issues.append(QualityIssue(
                    segment_id=str(segment_id),
                    category=hit.category,
                    subcategory=hit.subcategory,
                    source=source,
                    target=target,
                    language=language,
                    domain=self.base.domain,
                    evidence=hit.evidence,
                    detector="polarity_rule",
                    original_signal=hit.signal,
                    risk="unassigned"
                ))

        if self.enable_neural:

            result = self.neural.assess(source, target)

            if result.review_required:

                issues.append(QualityIssue(
                    segment_id=str(segment_id),
                    category="Unmapped",
                    subcategory="Unspecified",
                    source=source,
                    target=target,
                    language=language,
                    domain=self.base.domain,
                    evidence=(
                        f"Cosine similarity: "
                        f"{result.similarity:.4f}; "
                        f"threshold: {result.threshold}; "
                        f"model: {result.model}. "
                        "Human semantic review required."
                    ),
                    detector="neural_similarity",
                    original_signal="Low semantic similarity",
                    risk="unassigned"
                ))

        return issues

    def run(self, dataset):

        if not isinstance(dataset, list) or not dataset:
            raise ValueError("Invalid dataset")

        issues = []
        seen = set()

        for index, row in enumerate(dataset, 1):

            if not isinstance(row, dict):
                raise ValueError("Invalid segment record")

            segment_id = str(
                row.get("id", f"SEG-{index:04d}")
            )

            if segment_id in seen:
                raise ValueError("Duplicate segment ID")

            seen.add(segment_id)

            issues.extend(self.assess(
                segment_id,
                row["source"],
                row["after"],
                row["lang"]
            ))

        engines = self.config["engines"].copy()
        engines["polarity"] = self.enable_polarity
        engines["neural"] = self.enable_neural

        return {
            "project": "ERNESTO",
            "version": "0.7.0-dev",
            "domain": self.base.domain,
            "enabled_engines": engines,
            "segments": len(dataset),
            "issue_candidates": len(issues),
            "confirmed_errors": None,
            "flagged_segments": len({
                issue.segment_id for issue in issues
            }),
            "detector_distribution": dict(Counter(
                issue.detector for issue in issues
            )),
            "issues": [
                issue.to_dict() for issue in issues
            ]
        }
