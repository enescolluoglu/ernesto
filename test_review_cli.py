import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

from ernesto_review import ReviewSession
from ernesto_review_cli import (
    review_finding,
    run_review
)
from ernesto_persistence import load_session


class ReviewCLITests(unittest.TestCase):

    def setUp(self):

        self.report = {
            "review_groups": [{
                "findings": [{
                    "segment_id": "SEG-0001",
                    "source": "Hello {name}",
                    "target": "Merhaba",
                    "language": "tr",
                    "category": "Design",
                    "original_signal":
                        "Placeholder mismatch",
                    "detector": "structural_rule",
                    "evidence": "Missing {name}",
                    "severity_proposal": {
                        "severity": "major",
                        "reason": "Functional impact"
                    }
                }]
            }]
        }

        self.session = ReviewSession(self.report)

        self.finding_id = next(
            iter(self.session.findings)
        )

        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.path = (
            Path(self.temp.name) / "session.json"
        )

    def review(self, inputs):

        with patch(
            "builtins.input", side_effect=inputs
        ), patch("builtins.print"):

            return review_finding(
                self.session,
                self.finding_id,
                "reviewer-01"
            )

    def test_confirm(self):

        self.review([
            "c", "major", "Missing variable"
        ])

        self.assertEqual(
            self.session.summary()["confirmed"], 1
        )

    def test_reject(self):

        self.review(["r", "False positive"])

        self.assertEqual(
            self.session.summary()["rejected"], 1
        )

    def test_defer(self):

        self.review(["d", "More context needed"])

        self.assertEqual(
            self.session.summary()["deferred"], 1
        )

    def test_skip(self):

        self.assertEqual(
            self.review(["s"]), "skip"
        )

        self.assertEqual(len(self.session.history), 0)

    def test_quit(self):

        self.assertEqual(
            self.review(["q"]), "quit"
        )

    def test_invalid_command(self):

        self.review(["invalid", "s"])

        self.assertEqual(len(self.session.history), 0)

    def test_invalid_severity(self):

        self.review(["c", "invalid", "s"])

        self.assertEqual(len(self.session.history), 0)

    def test_empty_reason(self):

        self.review(["r", "", "s"])

        self.assertEqual(len(self.session.history), 0)

    def test_saved_decision(self):

        with patch(
            "builtins.input",
            side_effect=["c", "major", "Reviewed"]
        ), patch("builtins.print"):

            run_review(
                self.session,
                self.path,
                "reviewer-01"
            )

        loaded = load_session(
            self.report, self.path
        )

        self.assertEqual(
            loaded.summary()["confirmed"], 1
        )

    def test_confirmed_finding_skipped(self):

        self.review(["c", "major", "Reviewed"])

        with patch(
            "builtins.input"
        ) as mocked, patch("builtins.print"):

            run_review(
                self.session,
                self.path,
                "reviewer-01"
            )

        mocked.assert_not_called()


if __name__ == "__main__":
    unittest.main()
