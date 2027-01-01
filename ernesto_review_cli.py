"""ERNESTO — Interactive human review workspace."""

import argparse
import json

from pathlib import Path
from ernesto_review import ReviewSession
from ernesto_persistence import (
    load_session,
    save_session
)


COMMANDS = {
    "c": "confirmed",
    "r": "rejected",
    "d": "deferred"
}


def review_finding(session, finding_id, reviewer):

    finding = session.findings[finding_id]

    print("\n" + "=" * 65)
    print("ERNESTO — HUMAN REVIEW")
    print("=" * 65)

    print("Segment:", finding["segment_id"])
    print("Language:", finding["language"])
    print("Source:", finding["source"])
    print("Target:", finding["target"])
    print("Category:", finding["category"])
    print("Signal:", finding["original_signal"])
    print("Detector:", finding["detector"])
    print("Evidence:", finding["evidence"])

    proposal = finding.get("severity_proposal", {})

    print(
        "Proposed severity:",
        proposal.get("severity") or "Unassigned"
    )

    print("Reason:", proposal.get("reason", "-"))

    while True:

        command = input(
            "\n[C]onfirm [R]eject [D]efer "
            "[S]kip [Q]uit: "
        ).strip().lower()

        if command == "q":
            return "quit"

        if command == "s":
            return "skip"

        if command not in COMMANDS:
            print("Invalid command.")
            continue

        decision = COMMANDS[command]
        severity = None

        if decision == "confirmed":

            severity = input(
                "Severity (critical/major/minor): "
            ).strip().lower()

            if severity not in (
                "critical", "major", "minor"
            ):
                print("Invalid severity.")
                continue

        reason = input(
            "Decision rationale: "
        ).strip()

        if not reason:
            print("A rationale is required.")
            continue

        session.decide(
            finding_id,
            reviewer,
            decision,
            severity,
            reason
        )

        return "recorded"


def run_review(session, path, reviewer):

    latest = session.latest_decisions()

    for finding_id in session.findings:

        event = latest.get(finding_id)

        if event and event["decision"] in (
            "confirmed", "rejected"
        ):
            continue

        result = review_finding(
            session,
            finding_id,
            reviewer
        )

        if result == "quit":
            break

        if result == "recorded":
            save_session(session, path)
            print("Decision saved.")

    print("\nREVIEW SUMMARY")

    for key, value in session.summary().items():
        print(f"{key}: {value}")


def main():

    parser = argparse.ArgumentParser(
        description="ERNESTO Interactive Review"
    )

    parser.add_argument("report", type=Path)

    parser.add_argument(
        "--session",
        type=Path,
        default=Path("audit_review/session.json")
    )

    parser.add_argument(
        "--reviewer",
        required=True
    )

    args = parser.parse_args()

    if not args.reviewer.strip():
        parser.error("Reviewer cannot be empty")

    if args.report.resolve() == args.session.resolve():
        parser.error("Report and session must differ")

    report = json.loads(
        args.report.read_text(encoding="utf-8")
    )

    if args.session.exists():

        session = load_session(
            report, args.session
        )

    else:

        session = ReviewSession(report)
        save_session(session, args.session)

    try:

        run_review(
            session,
            args.session,
            args.reviewer
        )

    except (KeyboardInterrupt, EOFError):

        print("\nReview interrupted.")
        print("Previously saved decisions are preserved.")


if __name__ == "__main__":
    main()
