"""ERNESTO — Multilingual API regression benchmark."""

import json
import time

from pathlib import Path
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from ernesto_api import app


def metrics(rows):

    tp = sum(r["expected"] and r["predicted"] for r in rows)
    tn = sum(not r["expected"] and not r["predicted"] for r in rows)
    fp = sum(not r["expected"] and r["predicted"] for r in rows)
    fn = sum(r["expected"] and not r["predicted"] for r in rows)

    def div(a, b):
        return a / b if b else 0.0

    return {
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "precision": div(tp, tp + fp),
        "recall": div(tp, tp + fn),
        "f1": div(2 * tp, 2 * tp + fp + fn),
        "accuracy": div(tp + tn, len(rows))
    }


def main():

    path = Path(
        "research/benchmark/datasets/evaluation_v06_50.json"
    )

    dataset = json.loads(path.read_text(encoding="utf-8"))

    if len(dataset) != 50:
        raise ValueError("Unexpected dataset size")

    segments = [
        {
            "segment_id": item["id"],
            "source": item["source"],
            "target": item["after"],
            "language": item["lang"]
        }
        for item in dataset
    ]

    with TestClient(app) as client:

        start = time.perf_counter()

        response = client.post(
            "/v1/analyze/batch",
            json={"segments": segments}
        )

        response.raise_for_status()

        elapsed = time.perf_counter() - start

    data = response.json()

    results = {
        item["segment_id"]: item
        for item in data["results"]
    }

    if (
        len(results) != len(dataset)
        or len(data["results"]) != len(dataset)
    ):
        raise ValueError("Missing or duplicate results")

    rows = []

    for item in dataset:

        result = results[item["id"]]

        row = {
            "id": item["id"],
            "language": item["lang"],
            "category": item["category"],
            "expected": item["has_error"],
            "predicted": result["review_required"],
            "detectors": [
                issue["detector"]
                for issue in result["issues"]
            ]
        }

        rows.append(row)

    overall = metrics(rows)

    languages = sorted({
        row["language"] for row in rows
    })

    by_language = {
        lang: metrics([
            row for row in rows
            if row["language"] == lang
        ])
        for lang in languages
    }

    errors = [
        row for row in rows
        if row["expected"] != row["predicted"]
    ]

    report = {
        "project": "ERNESTO",
        "experiment": "Multilingual API Regression",
        "api_version": app.version,
        "dataset_size": len(rows),
        "independent_evaluation": False,
        "elapsed_seconds_including_initialization": elapsed,
        "overall": overall,
        "by_language": by_language,
        "misclassifications": errors,
        "records": rows
    }

    folder = Path("research/benchmark/results")
    folder.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output = folder / f"regression_v08_{stamp}.json"

    output.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n=== MULTILINGUAL REGRESSION ===")

    for key, value in overall.items():
        print(key, round(value, 4))

    print("\n=== LANGUAGE RESULTS ===")

    for lang, values in by_language.items():
        print(lang, values)

    print("\n=== MISCLASSIFICATIONS ===")

    for row in errors:
        print(row)

    print("Total:", len(errors))
    print("Elapsed:", round(elapsed, 3), "seconds")
    print("Report:", output)


if __name__ == "__main__":
    main()
