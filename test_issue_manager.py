import unittest
from copy import deepcopy

from ernesto_issue_manager import (
    consolidate_issues,
    suggest_severity,
    enrich_report
)


class IssueManagerTests(unittest.TestCase):

    def setUp(self):

        self.issue = {
            "segment_id": "SEG-0001",
            "category": "Design",
            "subcategory": "Markup",
            "domain": "software",
            "detector": "structural_rule",
            "original_signal": "Placeholder mismatch",
            "evidence": "Missing {name}",
            "severity": None,
            "status": "candidate",
            "review_required": True
        }

    def test_exact_duplicate(self):

        groups = consolidate_issues([
            self.issue, self.issue
        ])

        self.assertEqual(len(groups), 1)
        self.assertEqual(
            groups[0]["raw_candidate_count"], 2
        )
        self.assertEqual(
            groups[0]["unique_candidate_count"], 1
        )

    def test_different_detectors_preserved(self):

        other = deepcopy(self.issue)
        other["detector"] = "semantic_rule"

        groups = consolidate_issues([
            self.issue, other
        ])

        self.assertEqual(
            groups[0]["unique_candidate_count"], 2
        )

    def test_different_segments(self):

        other = deepcopy(self.issue)
        other["segment_id"] = "SEG-0002"

        self.assertEqual(len(consolidate_issues([
            self.issue, other
        ])), 2)

    def test_different_evidence(self):

        other = deepcopy(self.issue)
        other["evidence"] = "Missing {count}"

        groups = consolidate_issues([
            self.issue, other
        ])

        self.assertEqual(
            groups[0]["unique_candidate_count"], 2
        )

    def test_major_proposal(self):

        self.assertEqual(
            suggest_severity(self.issue)["severity"],
            "major"
        )

    def test_medical_review(self):

        self.issue["domain"] = "medical"

        self.assertIsNone(
            suggest_severity(self.issue)["severity"]
        )

    def test_numeric_context(self):

        self.issue["original_signal"] = "Numeric mismatch"

        self.assertIsNone(
            suggest_severity(self.issue)["severity"]
        )

    def test_original_preserved(self):

        original = deepcopy(self.issue)

        consolidate_issues([self.issue])

        self.assertEqual(self.issue, original)

    def test_human_review_required(self):

        groups = consolidate_issues([self.issue])

        self.assertTrue(groups[0]["review_required"])

        self.assertIsNone(
            groups[0]["confirmed_error_count"]
        )

    def test_empty_input(self):

        self.assertEqual(consolidate_issues([]), [])

    def test_enriched_report(self):

        report = {"issues": [self.issue]}

        result = enrich_report(report)

        self.assertEqual(
            result["review_summary"]["raw_candidates"],
            1
        )

        self.assertNotIn("review_groups", report)

    def test_severity_not_confirmed(self):

        groups = consolidate_issues([self.issue])

        finding = groups[0]["findings"][0]

        self.assertIsNone(finding["severity"])

        self.assertEqual(
            finding["severity_proposal"]["severity"],
            "major"
        )


if __name__ == "__main__":
    unittest.main()
