import unittest
from copy import deepcopy

from ernesto_config import (
    load_config,
    validate_config
)

from ernesto_pipeline import QualityPipeline


class PipelineTests(unittest.TestCase):

    def setUp(self):
        self.config = load_config()

    def test_valid_config(self):
        self.assertEqual(
            validate_config(self.config),
            self.config
        )

    def test_invalid_engine(self):
        self.config["engines"]["semantic"] = "yes"

        with self.assertRaises(ValueError):
            validate_config(self.config)

    def test_unknown_engine(self):
        self.config["engines"]["unknown"] = True

        with self.assertRaises(ValueError):
            validate_config(self.config)

    def test_mandatory_human_approval(self):
        self.config["review"][
            "human_approval_required"
        ] = False

        with self.assertRaises(ValueError):
            validate_config(self.config)

    def test_automatic_repair_disabled(self):
        self.config["review"][
            "automatic_repair"
        ] = True

        with self.assertRaises(ValueError):
            validate_config(self.config)

    def test_terminology_detection(self):
        issues = QualityPipeline(self.config).assess(
            "1", "The trial ends.",
            "Dava sona eriyor.", "tr"
        )

        self.assertTrue(any(
            i.detector == "terminology_rule"
            for i in issues
        ))

    def test_structural_detection(self):
        issues = QualityPipeline(self.config).assess(
            "1", "Hello {name}", "Merhaba", "tr"
        )

        self.assertTrue(any(
            i.detector == "structural_rule"
            for i in issues
        ))

    def test_disabled_engine(self):
        self.config["engines"]["terminology"] = False

        issues = QualityPipeline(self.config).assess(
            "1", "The trial ends.",
            "Dava sona eriyor.", "tr"
        )

        self.assertFalse(any(
            i.detector == "terminology_rule"
            for i in issues
        ))

    def test_all_engines_disabled(self):

        for engine in self.config["engines"]:
            self.config["engines"][engine] = False

        issues = QualityPipeline(self.config).assess(
            "1", "Hello {name}", "Hello", "tr"
        )

        self.assertEqual(issues, [])

    def test_unsupported_language(self):

        with self.assertRaises(ValueError):
            QualityPipeline(self.config).assess(
                "1", "Hello", "Text", "ja"
            )

    def test_dataset_preserved(self):

        dataset = [{
            "source": "Hello {name}",
            "after": "Merhaba",
            "lang": "tr"
        }]

        original = deepcopy(dataset)

        QualityPipeline(self.config).run(dataset)

        self.assertEqual(dataset, original)

    def test_report_consistency(self):

        report = QualityPipeline(self.config).run([{
            "source": "Hello {name}",
            "after": "Merhaba",
            "lang": "tr"
        }])

        self.assertEqual(
            report["issue_candidates"],
            len(report["issues"])
        )

        self.assertIsNone(
            report["confirmed_errors"]
        )

    def test_duplicate_ids(self):

        record = {
            "id": "1",
            "source": "Hello",
            "after": "Merhaba",
            "lang": "tr"
        }

        with self.assertRaises(ValueError):
            QualityPipeline(self.config).run([
                record, record
            ])

    def test_review_status(self):

        issues = QualityPipeline(self.config).assess(
            "1", "Wait 15 minutes.",
            "50 dakika bekleyin.", "tr"
        )

        self.assertTrue(issues)

        self.assertTrue(all(
            i.review_required
            and i.severity is None
            and i.status == "candidate"
            for i in issues
        ))


if __name__ == "__main__":
    unittest.main()
