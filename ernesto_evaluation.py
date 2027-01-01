"""ERNESTO v0.6 — Scientific evaluation engine."""

import argparse
import json
from collections import defaultdict
from copy import deepcopy
from pathlib import Path

from ernesto_config import load_config
from ernesto_pipeline import QualityPipeline


def calculate_metrics(tp, tn, fp, fn):

    def divide(a, b):
        return a / b if b else None

    precision = divide(tp, tp + fp)
    recall = divide(tp, tp + fn)

    return {
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "precision": precision,
        "recall": recall,
        "f1": divide(2 * tp, 2 * tp + fp + fn),
        "accuracy": divide(
            tp + tn, tp + tn + fp + fn
        ),
        "segments": tp + tn + fp + fn
    }


def summarize(rows):

    counts = {"TP": 0, "TN": 0, "FP": 0, "FN": 0}

    for row in rows:
        counts[row["outcome"]] += 1

    return calculate_metrics(
        counts["TP"],
        counts["TN"],
        counts["FP"],
        counts["FN"]
    )


def validate_dataset(dataset):

    if not isinstance(dataset, list) or not dataset:
        raise ValueError("Empty or invalid dataset")

    ids = set()

    for record in dataset:

        if not isinstance(record, dict):
            raise ValueError("Invalid record")

        for field in (
            "id", "source", "after", "lang", "category"
        ):
            if not isinstance(record.get(field), str):
                raise ValueError(
                    f"Invalid field: {field}"
                )
            if not record[field].strip():
                raise ValueError(
                    f"Empty field: {field}"
                )

        if type(record.get("has_error")) is not bool:
            raise ValueError("Invalid reference label")

        if record["id"] in ids:
            raise ValueError("Duplicate segment ID")

        ids.add(record["id"])

    return dataset


def evaluate(dataset, config):

    validate_dataset(dataset)

    pipeline = QualityPipeline(config)

    rows = []

    for record in dataset:

        issues = pipeline.assess(
            record["id"],
            record["source"],
            record["after"],
            record["lang"]
        )

        expected = record["has_error"]
        predicted = bool(issues)

        if expected and predicted:
            outcome = "TP"
        elif not expected and not predicted:
            outcome = "TN"
        elif predicted:
            outcome = "FP"
        else:
            outcome = "FN"

        rows.append({
            "id": record["id"],
            "language": record["lang"],
            "category": record["category"],
            "source": record["source"],
            "target": record["after"],
            "expected": expected,
            "predicted": predicted,
            "outcome": outcome,
            "detectors": sorted({
                issue.detector for issue in issues
            }),
            "issues": [
                issue.to_dict() for issue in issues
            ]
        })

    by_language = defaultdict(list)
    by_category = defaultdict(list)

    for row in rows:
        by_language[row["language"]].append(row)
        by_category[row["category"]].append(row)

    return {
        "metrics": summarize(rows),
        "by_language": {
            key: summarize(value)
            for key, value in by_language.items()
        },
        "by_category": {
            key: summarize(value)
            for key, value in by_category.items()
        },
        "false_positives": [
            row for row in rows
            if row["outcome"] == "FP"
        ],
        "false_negatives": [
            row for row in rows
            if row["outcome"] == "FN"
        ],
        "rows": rows
    }


def ablation_study(dataset, config):

    baseline = evaluate(dataset, config)

    results = {
        "baseline": baseline["metrics"],
        "experiments": {}
    }

    for engine, enabled in config["engines"].items():

        if not enabled:
            continue

        modified = deepcopy(config)
        modified["engines"][engine] = False

        result = evaluate(dataset, modified)

        baseline_f1 = baseline["metrics"]["f1"]
        modified_f1 = result["metrics"]["f1"]

        delta = (
            baseline_f1 - modified_f1
            if baseline_f1 is not None
            and modified_f1 is not None
            else None
        )

        results["experiments"][engine] = {
            "disabled_engine": engine,
            "metrics": result["metrics"],
            "f1_contribution": delta
        }

    return results


def main():

    parser = argparse.ArgumentParser(
        description="ERNESTO Scientific Evaluation"
    )

    parser.add_argument("dataset", type=Path)

    parser.add_argument(
        "--config",
        default="config/pipeline.json"
    )

    parser.add_argument(
        "--output",
        type=Path,
        required=True
    )

    args = parser.parse_args()

    dataset = json.loads(
        args.dataset.read_text(encoding="utf-8")
    )

    config = load_config(args.config)

    report = {
        "project": "ERNESTO",
        "version": "0.6-dev",
        "evaluation_unit": "segment",
        "evaluation_type": "binary_error_detection",
        "dataset": str(args.dataset),
        "evaluation": evaluate(dataset, config),
        "ablation": ablation_study(dataset, config)
    }

    args.output.parent.mkdir(
        parents=True, exist_ok=True
    )

    with args.output.open("x", encoding="utf-8") as file:
        json.dump(
            report, file,
            ensure_ascii=False,
            indent=2
        )

    print("ERNESTO SCIENTIFIC EVALUATION")

    for key, value in report["evaluation"]["metrics"].items():
        print(f"{key}: {value}")

    print("Report:", args.output)


if __name__ == "__main__":
    main()
