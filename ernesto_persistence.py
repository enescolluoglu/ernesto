"""ERNESTO — Persistent human review sessions."""

import json
import os
import tempfile

from pathlib import Path
from datetime import datetime
from ernesto_review import ReviewSession


def save_session(session, path):

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            delete=False
        ) as file:

            temporary = Path(file.name)

            json.dump(
                session.export(),
                file,
                ensure_ascii=False,
                indent=2
            )

            file.flush()
            os.fsync(file.fileno())

        os.replace(temporary, path)

    finally:
        if temporary and temporary.exists():
            temporary.unlink()


def load_session(report, path):

    saved = json.loads(
        Path(path).read_text(encoding="utf-8")
    )

    session = ReviewSession(report)

    if saved["report_id"] != session.report_id:
        raise ValueError("Report fingerprint mismatch")

    if saved["findings"] != session.findings:
        raise ValueError("Finding records mismatch")

    for index, event in enumerate(saved["history"], 1):

        if event["event_id"] != index:
            raise ValueError("Invalid event sequence")

        if event["report_id"] != session.report_id:
            raise ValueError("Invalid event report ID")

        timestamp = datetime.fromisoformat(
            event["timestamp"]
        )

        if timestamp.utcoffset() is None:
            raise ValueError("Missing timestamp timezone")

        session.decide(
            event["finding_id"],
            event["reviewer"],
            event["decision"],
            event["severity"],
            event["reason"]
        )

        session.history[-1]["timestamp"] = (
            event["timestamp"]
        )

    if session.export() != saved:
        raise ValueError("Inconsistent review session")

    return session
