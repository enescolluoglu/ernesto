import unittest
from copy import deepcopy

from ernesto_config import load_config
from ernesto_evaluation import (
    calculate_metrics,
    validate_dataset,
    evaluate,
    ablation_study
)


class EvaluationTests(unittest.TestCase):

    def setUp(self):

        self.config = load_config()

        self.dataset = [
            {
                "id": "TEST-001",
                "source": "Hello {name}",
                "after": "Merhaba",
                "lang": "tr",
                "category": "structural",
                "has_error": True
            },
            {
                "id": "TEST-002",
                "source": "Hello {name}",
                "after": "Merhaba {name}",
                "lang": "tr",
                "category": "correct",
                "has_error": False
            }
        ]

    def test_perfect_metrics(self):

        metrics = calculate_metrics(5, 5, 0, 0)

        self.assertEqual(metrics["precision"], 1)
        self.assertEqual(metrics["recall"], 1)
        self.assertEqual(metrics["f1"], 1)

    def test_mixed_metrics(self):

        metrics = calculate_metrics(8, 7, 2, 3)

        self.assertAlmostEqual(
            metrics["precision"], 0.8
        )

        self.assertAlmostEqual(
            metrics["recall"], 8 / 11
        )

        self.assertAlmostEqual(
            metrics["f1"], 16 / 21
        )

        self.assertAlmostEqual(
            metrics["accuracy"], 0.75
        )

    def test_zero_denominator(self):

        metrics = calculate_metrics(0, 10, 0, 0)

        self.assertIsNone(metrics["precision"])
        self.assertIsNone(metrics["recall"])
        self.assertIsNone(metrics["f1"])

    def test_empty_dataset(self):

        with self.assertRaises(ValueError):
            validate_dataset([])

    def test_duplicate_ids(self):

        with self.assertRaises(ValueError):
            validate_dataset([
                self.dataset[0],
                self.dataset[0]
            ])

    def test_invalid_label(self):

        self.dataset[0]["has_error"] = "true"

        with self.assertRaises(ValueError):
            validate_dataset(self.dataset)

    def test_true_positive(self):

        result = evaluate(self.dataset, self.config)

        self.assertEqual(result["metrics"]["TP"], 1)

    def test_true_negative(self):

        result = evaluate(self.dataset, self.config)

        self.assertEqual(result["metrics"]["TN"], 1)

    def test_language_breakdown(self):

        result = evaluate(self.dataset, self.config)

        self.assertIn("tr", result["by_language"])

    def test_category_breakdown(self):

        result = evaluate(self.dataset, self.config)

        self.assertIn(
            "structural", result["by_category"]
        )

    def test_ablation(self):

        result = ablation_study(
            self.dataset, self.config
        )

        self.assertIn(
            "structural", result["experiments"]
        )

        self.assertEqual(
            result["experiments"]["structural"]
            ["metrics"]["FN"], 1
        )

    def test_dataset_preserved(self):

        original = deepcopy(self.dataset)

        evaluate(self.dataset, self.config)

        self.assertEqual(self.dataset, original)

    def test_config_preserved(self):

        original = deepcopy(self.config)

        ablation_study(self.dataset, self.config)

        self.assertEqual(self.config, original)


if __name__ == "__main__":
    unittest.main()
