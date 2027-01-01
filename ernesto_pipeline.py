"""ERNESTO — Unified quality assessment pipeline."""

import argparse
import json
from pathlib import Path
from collections import Counter

from ernesto_config import load_config, validate_config
from ernesto_v02 import classify, CLEAR
from ernesto_v03 import detect
from ernesto_v06 import QualityIssue, create_issue
from ernesto_structural import assess_structure
from ernesto_terminology import (
    load_termbase,
    assess_terminology
)


class QualityPipeline:

    def __init__(self, config):

        self.config = validate_config(config)
        self.engines = config["engines"]
        self.domain = config["domain"]

        self.termbase = None

        if self.engines["terminology"]:
            self.termbase = load_termbase(
                config["terminology"]["path"]
            )

    def assess(self, segment_id, source, target, language):

        if not all(
            isinstance(v, str) and v.strip()
            for v in (source, target, language)
        ):
            raise ValueError("Invalid segment input")

        if language not in self.config["supported_languages"]:
            raise ValueError(
                f"Unsupported language: {language}"
            )

        issues = []

        if self.engines["english_residue"]:

            signal, evidence = classify(
                source, target, language
            )

            if signal != CLEAR:
                issues.append(create_issue(
                    str(segment_id),
                    source,
                    target,
                    language,
                    self.domain,
                    signal,
                    evidence,
                    "english_residue",
                    "unassigned"
                ))

        if self.engines["semantic"]:

            for hit in detect(
                source, target, language, self.domain
            ):
                issues.append(create_issue(
                    str(segment_id),
                    source,
                    target,
                    language,
                    self.domain,
                    hit["category"],
                    hit["evidence"],
                    "semantic_rule",
                    hit["risk"]
                ))

        if self.engines["structural"]:

            for hit in assess_structure(source, target):

                issues.append(QualityIssue(
                    segment_id=str(segment_id),
                    category=hit.category,
                    subcategory=hit.subcategory,
                    source=source,
                    target=target,
                    language=language,
                    domain=self.domain,
                    evidence=hit.evidence,
                    detector="structural_rule",
                    original_signal=hit.signal,
                    risk=hit.risk
                ))

        if self.engines["terminology"]:

            for hit in assess_terminology(
                source,
                target,
                language,
                self.domain,
                self.termbase
            ):

                issues.append(QualityIssue(
                    segment_id=str(segment_id),
                    category=hit.category,
                    subcategory=hit.subcategory,
                    source=source,
                    target=target,
                    language=language,
                    domain=self.domain,
                    evidence=(
                        f"{hit.term_id}: {hit.evidence}"
                    ),
                    detector="terminology_rule",
                    original_signal=hit.signal,
                    risk=hit.risk
                ))

        return issues

    def run(self, dataset):

        if not isinstance(dataset, list) or not dataset:
            raise ValueError("Invalid dataset")

        issues = []
        seen_ids = set()

        for index, record in enumerate(dataset, 1):

            if not isinstance(record, dict):
                raise ValueError("Invalid segment record")

            segment_id = str(
                record.get("id", f"SEG-{index:04d}")
            )

            if segment_id in seen_ids:
                raise ValueError("Duplicate segment ID")

            seen_ids.add(segment_id)

            issues.extend(self.assess(
                segment_id,
                record["source"],
                record["after"],
                record["lang"]
            ))

        return {
            "project": "ERNESTO",
            "version": "0.6.0-dev",
            "domain": self.domain,
            "enabled_engines": self.engines.copy(),
            "segments": len(dataset),
            "issue_candidates": len(issues),
            "confirmed_errors": None,
            "flagged_segments": len({
                i.segment_id for i in issues
            }),
            "detector_distribution": dict(Counter(
                i.detector for i in issues
            )),
            "issues": [i.to_dict() for i in issues]
        }


def main():

    parser = argparse.ArgumentParser(
        description="ERNESTO Unified Quality Pipeline"
    )

    parser.add_argument("dataset", type=Path)

    parser.add_argument(
        "--config",
        default="config/pipeline.json"
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("audit_pipeline/report.json")
    )

    args = parser.parse_args()

    config = load_config(args.config)

    dataset = json.loads(
        args.dataset.read_text(encoding="utf-8")
    )

    report = QualityPipeline(config).run(dataset)

    args.output.parent.mkdir(
        parents=True, exist_ok=True
    )

    with args.output.open("x", encoding="utf-8") as file:

        json.dump(
            report, file,
            ensure_ascii=False,
            indent=2
        )

    print("ERNESTO — Unified Quality Pipeline")
    print("Segments:", report["segments"])
    print("Candidates:", report["issue_candidates"])
    print("Flagged segments:", report["flagged_segments"])
    print("Engines:", report["detector_distribution"])
    print("Report:", args.output)


if __name__ == "__main__":
    main()
