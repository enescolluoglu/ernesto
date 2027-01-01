import unittest
from copy import deepcopy

from ernesto_config import load_config
from ernesto_hybrid import HybridPipeline
from ernesto_neural import NeuralSemanticEngine


class MockEncoder:

    def encode(self, texts, **kwargs):
        return [[1, 0], [0, 1]]


class HybridTests(unittest.TestCase):

    def setUp(self):

        self.config = load_config()

        self.engine = NeuralSemanticEngine(
            encoder=MockEncoder()
        )

        self.pipeline = HybridPipeline(
            self.config,
            neural_engine=self.engine
        )

    def test_polarity_detection(self):

        issues = self.pipeline.assess(
            "1", "Do not delete the file.",
            "Dosyayı silin.", "tr"
        )

        self.assertIn(
            "polarity_rule",
            {i.detector for i in issues}
        )

    def test_neural_detection(self):

        issues = self.pipeline.assess(
            "1", "Save the document.",
            "Merhaba.", "tr"
        )

        self.assertIn(
            "neural_similarity",
            {i.detector for i in issues}
        )

    def test_structural_preserved(self):

        issues = self.pipeline.assess(
            "1", "Hello {name}", "Merhaba", "tr"
        )

        self.assertIn(
            "structural_rule",
            {i.detector for i in issues}
        )

    def test_neural_disabled(self):

        pipeline = HybridPipeline(
            self.config, enable_neural=False
        )

        issues = pipeline.assess(
            "1", "Save the file.",
            "Dosyayı kaydedin.", "tr"
        )

        self.assertNotIn(
            "neural_similarity",
            {i.detector for i in issues}
        )

    def test_polarity_disabled(self):

        pipeline = HybridPipeline(
            self.config,
            enable_polarity=False,
            enable_neural=False
        )

        issues = pipeline.assess(
            "1", "Do not delete.",
            "Silin.", "tr"
        )

        self.assertNotIn(
            "polarity_rule",
            {i.detector for i in issues}
        )

    def test_human_review(self):

        issues = self.pipeline.assess(
            "1", "Save the file.", "Merhaba.", "tr"
        )

        self.assertTrue(
            all(i.review_required for i in issues)
        )

    def test_severity_unassigned(self):

        issues = self.pipeline.assess(
            "1", "Save the file.", "Merhaba.", "tr"
        )

        self.assertTrue(
            all(i.severity is None for i in issues)
        )

    def test_dataset_preserved(self):

        dataset = [{
            "id": "1",
            "source": "Save the file.",
            "after": "Merhaba.",
            "lang": "tr"
        }]

        original = deepcopy(dataset)
        self.pipeline.run(dataset)

        self.assertEqual(dataset, original)

    def test_empty_dataset(self):

        with self.assertRaises(ValueError):
            self.pipeline.run([])

    def test_duplicate_ids(self):

        row = {
            "id": "1",
            "source": "Hello",
            "after": "Merhaba",
            "lang": "tr"
        }

        with self.assertRaises(ValueError):
            self.pipeline.run([row, row])

    def test_report(self):

        report = self.pipeline.run([{
            "source": "Hello",
            "after": "Merhaba",
            "lang": "tr"
        }])

        self.assertEqual(report["segments"], 1)
        self.assertIsNone(report["confirmed_errors"])
        self.assertEqual(report["flagged_segments"], 1)

    def test_config_preserved(self):

        original = deepcopy(self.config)

        self.pipeline.assess(
            "1", "Hello", "Merhaba", "tr"
        )

        self.assertEqual(self.config, original)


if __name__ == "__main__":
    unittest.main()
