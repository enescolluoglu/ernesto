"""ERNESTO — Issue consolidation and severity proposals."""

from collections import defaultdict
from copy import deepcopy
import json


def suggest_severity(issue):

    signal = issue["original_signal"]
    domain = issue["domain"]

    if domain in ("medical", "legal"):
        return {
            "severity": None,
            "reason": "Specialist contextual review required."
        }

    if domain == "software" and signal in (
        "Placeholder mismatch",
        "Invalid tag nesting"
    ):
        return {
            "severity": "major",
            "reason": "Potential software functionality impact."
        }

    if signal == "Numeric mismatch":
        return {
            "severity": None,
            "reason": "Numeric impact requires contextual review."
        }

    return {
        "severity": None,
        "reason": "Insufficient evidence for severity assignment."
    }


def consolidate_issues(issues):

    groups = defaultdict(list)

    for issue in issues:

        key = (
            issue["segment_id"],
            issue["category"],
            issue["subcategory"]
        )

        groups[key].append(deepcopy(issue))

    result = []

    for index, (key, candidates) in enumerate(
        groups.items(), 1
    ):

        segment_id, category, subcategory = key

        unique = {}

        for candidate in candidates:

            fingerprint = json.dumps(
                candidate,
                sort_keys=True,
                ensure_ascii=False
            )

            unique[fingerprint] = candidate

        findings = list(unique.values())

        result.append({
            "group_id": f"GROUP-{index:04d}",
            "segment_id": segment_id,
            "category": category,
            "subcategory": subcategory,
            "detectors": sorted({
                item["detector"] for item in findings
            }),
            "raw_candidate_count": len(candidates),
            "unique_candidate_count": len(findings),
            "confirmed_error_count": None,
            "status": "pending_review",
            "review_required": True,
            "findings": [
                {
                    **item,
                    "severity_proposal": suggest_severity(item)
                }
                for item in findings
            ]
        })

    return result


def enrich_report(report):

    result = deepcopy(report)

    groups = consolidate_issues(result["issues"])

    result["review_groups"] = groups

    result["review_summary"] = {
        "raw_candidates": len(result["issues"]),
        "unique_candidates": sum(
            g["unique_candidate_count"] for g in groups
        ),
        "review_groups": len(groups),
        "confirmed_errors": None
    }

    return result
