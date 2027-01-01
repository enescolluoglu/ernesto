"""ERNESTO v0.7 — Conservative hybrid repair validation."""

from collections import Counter
from ernesto_v04 import propose, validate


def issue_signature(issues):

    return Counter(
        (
            issue.detector,
            issue.category,
            issue.subcategory,
            issue.original_signal,
            "" if issue.detector == "neural_similarity"
            else issue.evidence
        )
        for issue in issues
    )


class HybridRepairEngine:

    def __init__(self, pipeline, max_similarity_drop=0.05):

        if not 0 <= max_similarity_drop <= 2:
            raise ValueError("Invalid similarity tolerance")

        self.pipeline = pipeline
        self.max_similarity_drop = max_similarity_drop

    def assess(self, segment_id, source, target, language):

        domain = self.pipeline.base.domain

        candidate = propose(
            source, target, language, domain
        )

        result = {
            "segment_id": str(segment_id),
            "source": source,
            "original_target": target,
            "final_translation": target,
            "language": language,
            "proposal": None,
            "status": "no_supported_proposal",
            "validation": [],
            "review_required": True,
            "similarity_before": None,
            "similarity_after": None
        }

        if candidate == target:
            return result

        result["proposal"] = candidate

        def reject(reason):
            result["status"] = "rejected"
            result["validation"].append(reason)
            return result

        valid, reason = validate(
            source,
            target,
            candidate,
            language,
            domain
        )

        if not valid:
            return reject(reason)

        result["validation"].append(
            "Legacy regression checks passed."
        )

        before = self.pipeline.assess(
            segment_id, source, target, language
        )

        after = self.pipeline.assess(
            segment_id, source, candidate, language
        )

        new_signals = (
            issue_signature(after)
            - issue_signature(before)
        )

        if new_signals:
            return reject(
                "New hybrid QA findings detected."
            )

        result["validation"].append(
            "No new hybrid QA findings detected."
        )

        if self.pipeline.enable_neural:

            neural = self.pipeline.neural

            old_score = neural.assess(
                source, target
            ).similarity

            new_score = neural.assess(
                source, candidate
            ).similarity

            result["similarity_before"] = old_score
            result["similarity_after"] = new_score

            if (
                old_score - new_score
                > self.max_similarity_drop
            ):
                return reject(
                    "Semantic similarity regression."
                )

            result["validation"].append(
                "Neural similarity safeguard passed."
            )

        else:
            result["validation"].append(
                "Neural validation disabled."
            )

        result["status"] = "proposed"

        result["validation"].append(
            "Human approval required."
        )

        return result
