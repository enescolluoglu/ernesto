import unittest
import tempfile
import json

from pathlib import Path
from copy import deepcopy

from ernesto_review import ReviewSession
from ernesto_persistence import (
    save_session,
    load_session
)
from ernesto_dashboard import render_dashboard


class PersistenceDashboardTests(unittest.TestCase):

    def setUp(self):

        self.report = {
            "segments": 1,
            "review_summary": {
                "raw_candidates": 1,
                "unique_candidates": 1,
                "review_groups": 1
            },
            "review_groups": [{
                "findings": [{
                    "segment_id": "SEG-0001",
                    "source": "Hello {name}",
                    "target": "Merhaba",
                    "language": "tr",
                    "domain": "software",
                    "category": "Design",
                    "subcategory": "Markup",
                    "detector": "structural_rule",
                    "original_signal":
                        "Placeholder mismatch",
                    "evidence": "Missing {name}",
                    "severity": None,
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

        self.path = (
            Path(self.temp.name) / "session.json"
        )

        self.addCleanup(self.temp.cleanup)

    def confirm(self):

        self.session.decide(
            self.finding_id,
            "reviewer-01",
            "confirmed",
            "major",
            "Missing variable"
        )

    def test_save_load(self):

        self.confirm()
        save_session(self.session, self.path)

        loaded = load_session(
            self.report, self.path
        )

        self.assertEqual(
            loaded.export(),
            self.session.export()
        )

    def test_pending_session(self):

        save_session(self.session, self.path)

        loaded = load_session(
            self.report, self.path
        )

        self.assertEqual(
            loaded.summary()["pending"], 1
        )

    def test_history_preserved(self):

        self.confirm()

        self.session.decide(
            self.finding_id,
            "reviewer-01",
            "rejected",
            None,
            "Reconsidered"
        )

        save_session(self.session, self.path)

        loaded = load_session(
            self.report, self.path
        )

        self.assertEqual(len(loaded.history), 2)

    def test_report_mismatch(self):

        save_session(self.session, self.path)

        modified = deepcopy(self.report)
        modified["segments"] = 2

        with self.assertRaises(ValueError):
            load_session(modified, self.path)

    def test_invalid_sequence(self):

        self.confirm()
        save_session(self.session, self.path)

        data = json.loads(self.path.read_text())
        data["history"][0]["event_id"] = 99

        self.path.write_text(json.dumps(data))

        with self.assertRaises(ValueError):
            load_session(self.report, self.path)

    def test_dashboard_brand(self):

        html = render_dashboard(self.report)

        self.assertIn("ERNESTO", html)

    def test_dashboard_evidence(self):

        html = render_dashboard(self.report)

        self.assertIn("Missing {name}", html)

    def test_html_escaping(self):

        finding = self.report[
            "review_groups"
        ][0]["findings"][0]

        finding["target"] = "<script>alert(1)</script>"

        html = render_dashboard(self.report)

        self.assertNotIn(
            "<script>alert(1)</script>", html
        )

        self.assertIn("&lt;script&gt;", html)

    def test_review_status(self):

        self.confirm()

        html = render_dashboard(
            self.report,
            self.session.export()
        )

        self.assertIn(
            'data-status="confirmed"', html
        )

    def test_dashboard_report_mismatch(self):

        modified = deepcopy(self.report)
        modified["segments"] = 2

        with self.assertRaises(ValueError):
            render_dashboard(
                modified,
                self.session.export()
            )

    def test_original_preserved(self):

        original = deepcopy(self.report)

        render_dashboard(self.report)

        self.assertEqual(self.report, original)

    def test_updated_session(self):

        save_session(self.session, self.path)

        self.confirm()

        save_session(self.session, self.path)

        loaded = load_session(
            self.report, self.path
        )

        self.assertEqual(
            loaded.summary()["confirmed"], 1
        )


if __name__ == "__main__":
    unittest.main()
