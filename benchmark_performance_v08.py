"""ERNESTO — Local API performance benchmark."""

import json
import platform
import statistics
import time

from datetime import datetime, timezone
from pathlib import Path

from fastapi.testclient import TestClient
from ernesto_api import app


DATASET = Path(
    "research/benchmark/datasets/evaluation_v06_50.json"
)


def build_batch(dataset, size):

    return {
        "segments": [
            {
                "segment_id": f"PERF-{i:04d}",
                "source": dataset[i % len(dataset)]["source"],
                "target": dataset[i % len(dataset)]["after"],
                "language": dataset[i % len(dataset)]["lang"]
            }
            for i in range(size)
        ]
    }


def measure(client, payload):

    start = time.perf_counter()

    response = client.post(
        "/v1/analyze/batch",
        json=payload
    )

    elapsed = time.perf_counter() - start

    response.raise_for_status()

    result = response.json()

    if result["segments"] != len(payload["segments"]):
        raise ValueError("Unexpected segment count")

    return elapsed


def main():

    dataset = json.loads(
        DATASET.read_text(encoding="utf-8")
    )

    sizes = [1, 5, 10, 25, 50, 100]

    results = []

    with TestClient(app) as client:

        print("\n=== COLD START ===")

        cold = measure(
            client,
            build_batch(dataset, 1)
        )

        print("Cold start:", round(cold, 4), "seconds")

        print("\n=== WARM PERFORMANCE ===")

        for size in sizes:

            payload = build_batch(dataset, size)

            durations = [
                measure(client, payload)
                for _ in range(3)
            ]

            median = statistics.median(durations)

            result = {
                "segments": size,
                "runs": 3,
                "median_seconds": median,
                "minimum_seconds": min(durations),
                "maximum_seconds": max(durations),
                "milliseconds_per_segment": (
                    median * 1000 / size
                ),
                "segments_per_second": size / median,
                "raw_durations": durations
            }

            results.append(result)

            print(
                f"{size:3d} segments | "
                f"{median:.4f} sec | "
                f"{size / median:.2f} segments/sec"
            )

    report = {
        "project": "ERNESTO",
        "api_version": app.version,
        "benchmark": "local_in_process",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "cold_start_seconds": cold,
        "repeated_dataset": True,
        "results": results
    }

    folder = Path("research/performance")
    folder.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S"
    )

    path = folder / f"performance_{stamp}.json"

    path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\nReport:", path)


if __name__ == "__main__":
    main()
