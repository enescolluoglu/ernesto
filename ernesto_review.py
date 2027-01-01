"""ERNESTO — Human-in-the-loop quality review."""

import hashlib
import json
from copy import deepcopy
from datetime import datetime, timezone


DECISIONS = {"confirmed", "rejected", "deferred"}
SEVERITIES = {"critical", "major", "minor"}


def fingerprint(value):

    payload = json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    )

    return hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()


class ReviewSession:

    def __init__(self, report):

        self.report = deepcopy(report)
        self.report_id = fingerprint(report)
        self.findings = {}
        self.history = []

        for group in self.report["review_groups"]:

            for finding in group["findings"]:

                finding_id = fingerprint(finding)

                self.findings[finding_id] = finding

    def decide(
        self,
        finding_id,
        reviewer,
        decision,
        severity=None,
        reason=""
    ):

        if finding_id not in self.findings:
            raise ValueError("Unknown finding")

        if decision not in DECISIONS:
            raise ValueError("Invalid review decision")

        if not isinstance(reviewer, str) or not reviewer.strip():
            raise ValueError("Reviewer is required")

        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Decision reason is required")

        if decision == "confirmed":

            if severity not in SEVERITIES:
                raise ValueError(
                    "Confirmed findings require severity"
                )

        elif severity is not None:

            raise ValueError(
                "Only confirmed findings may have severity"
            )

        event = {
            "event_id": len(self.history) + 1,
            "report_id": self.report_id,
            "finding_id": finding_id,
            "reviewer": reviewer.strip(),
            "decision": decision,
            "severity": severity,
            "reason": reason.strip(),
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

        self.history.append(event)

        return deepcopy(event)

    def latest_decisions(self):

        latest = {}

        for event in self.history:
            latest[event["finding_id"]] = event

        return deepcopy(latest)

    def summary(self):

        latest = self.latest_decisions()

        counts = {
            "confirmed": 0,
            "rejected": 0,
            "deferred": 0,
            "pending": 0
        }

        for finding_id in self.findings:

            event = latest.get(finding_id)

            if event is None:
                counts["pending"] += 1

            else:
                counts[event["decision"]] += 1

        return {
            "total_findings": len(self.findings),
            **counts,
            "review_events": len(self.history)
        }

    def export(self):

        return {
            "project": "ERNESTO",
            "report_id": self.report_id,
            "summary": self.summary(),
            "findings": deepcopy(self.findings),
            "decisions": self.latest_decisions(),
            "history": deepcopy(self.history)
        }
