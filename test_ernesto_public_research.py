import copy
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ernesto_workspace import read_aggregate, read_public_aggregate


class PublicResearchTests(unittest.TestCase):

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.root = Path(self.tmp.name)
        self.path = self.root / "research/public_aggregates.json"
        self.path.parent.mkdir(parents=True)

        self.data = {
            "schema_version": 1,
            "prototype": True,
            "independent_synthetic_validation": False,
            "results": [
                {
                    "cohort": label,
                    "n": n,
                    "precision": 0.7,
                    "recall": 0.8,
                    "f1": 0.7466666667,
                }
                for label, n in [
                    ("Synthetic challenge · original calibrated", 300),
                    ("WMT2020 EN–DE · original calibrated", 200),
                    ("Fresh synthetic probe · original fixed", 100),
                    ("Fresh synthetic probe · prior calibrated", 100),
                ]
            ],
        }

    def write(self, data=None):
        self.path.write_text(
            json.dumps(self.data if data is None else data),
            encoding="utf-8"
        )

    def test_valid_public_metrics(self):
        self.write()
        self.assertEqual(len(read_public_aggregate(self.root)), 4)

    def test_missing_file(self):
        self.assertEqual(read_public_aggregate(self.root), [])

    def test_malformed_json(self):
        self.path.write_text("{invalid")
        self.assertEqual(read_public_aggregate(self.root), [])

    def test_fallback(self):
        self.write()
        result = read_aggregate(self.root)
        self.assertEqual(len(result["results"]), 4)

    def test_private_field_rejected(self):
        self.data["results"][0]["source"] = "PRIVATE"
        self.write()
        self.assertEqual(read_public_aggregate(self.root), [])

    def test_invalid_metric_range(self):
        for value in [-0.1, 1.1, float("nan"), float("inf")]:
            with self.subTest(value=value):
                data = copy.deepcopy(self.data)
                data["results"][0]["f1"] = value
                self.write(data)
                self.assertEqual(read_public_aggregate(self.root), [])

    def test_invalid_metric_type(self):
        self.data["results"][0]["precision"] = "0.7"
        self.write()
        self.assertEqual(read_public_aggregate(self.root), [])

    def test_boolean_metric_rejected(self):
        self.data["results"][0]["recall"] = True
        self.write()
        self.assertEqual(read_public_aggregate(self.root), [])

    def test_unknown_cohort(self):
        self.data["results"][0]["cohort"] = "UNKNOWN"
        self.write()
        self.assertEqual(read_public_aggregate(self.root), [])

    def test_duplicate_cohort(self):
        self.data["results"][1] = self.data["results"][0].copy()
        self.write()
        self.assertEqual(read_public_aggregate(self.root), [])

    def test_wrong_sample_size(self):
        self.data["results"][0]["n"] = 999
        self.write()
        self.assertEqual(read_public_aggregate(self.root), [])

    def test_invalid_schema(self):
        self.data["schema_version"] = 2
        self.write()
        self.assertEqual(read_public_aggregate(self.root), [])

    def test_false_validation_claim(self):
        self.data["independent_synthetic_validation"] = True
        self.write()
        self.assertEqual(read_public_aggregate(self.root), [])

    def test_oversized_file(self):
        self.path.write_bytes(b"x" * 65537)
        self.assertEqual(read_public_aggregate(self.root), [])

    def test_private_checkpoint_precedence(self):
        self.write()

        path = (
            self.root / "research/academic_v10/checkpoint_test"
            / "CHECKPOINT_SUMMARY.json"
        )

        path.parent.mkdir(parents=True)

        metric = {
            "n": 100,
            "precision": 0.5,
            "recall": 0.6,
            "f1": 0.55,
            "source": "PRIVATE",
        }

        path.write_text(json.dumps({
            "new_probe_original": {
                "overall": {
                    "hybrid_fixed": metric,
                    "hybrid_calibrated": metric,
                }
            }
        }))

        result = read_aggregate(self.root)

        self.assertEqual(len(result["results"]), 2)
        self.assertNotIn("PRIVATE", json.dumps(result))


if __name__ == "__main__":
    unittest.main()
