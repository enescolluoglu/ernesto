"""ERNESTO v0.6 — Preliminary MQM-aligned issue model."""

from dataclasses import dataclass, asdict
from typing import Optional
import argparse
import json
from pathlib import Path

from ernesto_v02 import classify, CLEAR
from ernesto_v03 import detect
from ernesto_structural import assess_structure

VERSION = "0.6.0-dev"

MQM_MAPPING = {
    "Exact copy": ("Accuracy", "Untranslated"),
    "Likely English": ("Accuracy", "Untranslated"),
    "English command": ("Accuracy", "Untranslated"),
    "Terminology ambiguity": ("Terminology", "Unspecified"),
    "Semantic mismatch": ("Accuracy", "Mistranslation"),
    "Temporal semantics": ("Accuracy", "Mistranslation"),
    "Mixed language": ("Accuracy", "Untranslated"),
}


@dataclass(frozen=True)
class QualityIssue:
    segment_id: str
    category: str
    subcategory: str
    source: str
    target: str
    language: str
    domain: str
    evidence: str
    detector: str
    original_signal: str
    risk: str
    severity: Optional[str] = None
    review_required: bool = True
    status: str = "candidate"

    def to_dict(self):
        return asdict(self)


def create_issue(segment_id, source, target, language,
                 domain, signal, evidence, detector, risk):

    category, subcategory = MQM_MAPPING.get(
        signal, ("Unmapped", "Unspecified")
    )

    return QualityIssue(
        segment_id=str(segment_id),
        category=category,
        subcategory=subcategory,
        source=source,
        target=target,
        language=language,
        domain=domain,
        evidence=evidence,
        detector=detector,
        original_signal=signal,
        risk=risk
    )


def assess_segment(segment_id, source, target,
                   language, domain="unknown"):

    if not all(
        isinstance(value, str) and value.strip()
        for value in (source, target, language, domain)
    ):
        raise ValueError("Invalid segment input")

    issues = []

    signal, evidence = classify(
        source, target, language
    )

    if signal != CLEAR:
        issues.append(create_issue(
            segment_id, source, target, language,
            domain, signal, evidence,
            "english_residue", "unassigned"
        ))

    for hit in detect(
        source, target, language, domain
    ):
        issues.append(create_issue(
            segment_id, source, target, language,
            domain, hit["category"], hit["evidence"],
            "semantic_rule", hit["risk"]
        ))


    for hit in assess_structure(source, target):
        issues.append(QualityIssue(
            segment_id=str(segment_id),
            category=hit.category,
            subcategory=hit.subcategory,
            source=source,
            target=target,
            language=language,
            domain=domain,
            evidence=hit.evidence,
            detector="structural_rule",
            original_signal=hit.signal,
            risk=hit.risk
        ))

    return issues


def assess_dataset(data, domain="unknown"):

    if not isinstance(data, list) or not data:
        raise ValueError("Expected a non-empty dataset")

    issues = []

    for index, record in enumerate(data, 1):

        if not isinstance(record, dict):
            raise ValueError("Invalid dataset record")

        issues.extend(assess_segment(
            record.get("id", f"SEG-{index:04d}"),
            record["source"],
            record["after"],
            record["lang"],
            record.get("domain", domain)
        ))

    return issues


def main():

    parser = argparse.ArgumentParser(
        description=__doc__
    )

    parser.add_argument("dataset", type=Path)

    parser.add_argument(
        "--domain",
        choices=["unknown", "software", "legal", "medical"],
        default="unknown"
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("audit_v06/issues.json")
    )

    args = parser.parse_args()

    try:
        data = json.loads(
            args.dataset.read_text(encoding="utf-8")
        )

        issues = assess_dataset(data, args.domain)

        report = {
            "project": "ERNESTO",
            "version": VERSION,
            "segments": len(data),
            "issue_candidates": len(issues),
            "confirmed_errors": None,
            "issues": [
                issue.to_dict() for issue in issues
            ]
        }

        args.output.parent.mkdir(
            parents=True, exist_ok=True
        )

        with args.output.open(
            "x", encoding="utf-8"
        ) as output:
            json.dump(
                report, output,
                ensure_ascii=False, indent=2
            )

    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))

    print("ERNESTO", VERSION)
    print("Segments:", len(data))
    print("Issue candidates:", len(issues))
    print("Report:", args.output.resolve())


if __name__ == "__main__":
    main()
