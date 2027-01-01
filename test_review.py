import unittest
from copy import deepcopy

from ernesto_review import (
    ReviewSession,
    fingerprint
)


class ReviewTests(unittest.TestCase):

    def setUp(self):

        self.report = {
            "review_groups": [{
                "findings": [{
                    "segment_id": "SEG-0001",
                    "source": "Hello {name}",
                    "target": "Merhaba",
                    "severity": None,
                    "status": "candidate"
                }]
            }]
        }

        self.session = ReviewSession(self.report)
        self.finding_id = next(
            iter(self.session.findings)
        )

    def decide(self, decision="confirmed",
               severity="major", reason="Reviewed"):

        return self.session.decide(
            self.finding_id,
            "reviewer-01",
            decision,
            severity,
            reason
        )

    def test_pending(self):

        self.assertEqual(
            self.session.summary()["pending"], 1
        )

    def test_confirm(self):

        self.decide()

        self.assertEqual(
            self.session.summary()["confirmed"], 1
        )

    def test_reject(self):

        self.decide("rejected", None)

        self.assertEqual(
            self.session.summary()["rejected"], 1
        )

    def test_defer(self):

        self.decide("deferred", None)

        self.assertEqual(
            self.session.summary()["deferred"], 1
        )

    def test_missing_severity(self):

        with self.assertRaises(ValueError):
            self.decide("confirmed", None)

    def test_invalid_severity(self):

        with self.assertRaises(ValueError):
            self.decide("confirmed", "unknown")

    def test_rejected_with_severity(self):

        with self.assertRaises(ValueError):
            self.decide("rejected", "major")

    def test_reason_required(self):

        with self.assertRaises(ValueError):
            self.decide(reason="")

    def test_reviewer_required(self):

        with self.assertRaises(ValueError):
            self.session.decide(
                self.finding_id,
                "",
                "confirmed",
                "major",
                "Reviewed"
            )

    def test_unknown_finding(self):

        with self.assertRaises(ValueError):
            self.session.decide(
                "unknown",
                "reviewer-01",
                "confirmed",
                "major",
                "Reviewed"
            )

    def test_history_preserved(self):

        self.decide()
        self.decide("rejected", None)

        self.assertEqual(
            len(self.session.history), 2
        )

        self.assertEqual(
            self.session.summary()["rejected"], 1
        )

    def test_original_report_preserved(self):

        original = deepcopy(self.report)

        self.decide()

        self.assertEqual(self.report, original)

    def test_timestamp(self):

        event = self.decide()

        self.assertTrue(
            event["timestamp"].endswith("+00:00")
        )

    def test_stable_fingerprint(self):

        self.assertEqual(
            fingerprint({"a": 1, "b": 2}),
            fingerprint({"b": 2, "a": 1})
        )

    def test_export(self):

        self.decide()

        exported = self.session.export()

        self.assertEqual(
            exported["summary"]["confirmed"], 1
        )

        self.assertEqual(
            len(exported["history"]), 1
        )

    def test_invalid_decision(self):

        with self.assertRaises(ValueError):
            self.decide("invalid", None)


if __name__ == "__main__":
    unittest.main()
