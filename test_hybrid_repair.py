import unittest
from types import SimpleNamespace

from ernesto_hybrid_repair import HybridRepairEngine


class MockNeural:

    def __init__(self, before=0.8, after=0.9):
        self.before = before
        self.after = after

    def assess(self, source, target):

        score = (
            self.after
            if "erneuert" in target
            else self.before
        )

        return SimpleNamespace(similarity=score)


class MockPipeline:

    def __init__(self):
        self.base = SimpleNamespace(domain="software")
        self.enable_neural = True
        self.neural = MockNeural()
        self.new_signal = False

    def assess(self, segment_id, source, target, language):

        if self.new_signal and "erneuert" in target:

            return [SimpleNamespace(
                detector="structural_rule",
                category="Design",
                subcategory="Markup",
                original_signal="New regression",
                evidence="Unexpected change"
            )]

        return []


class HybridRepairTests(unittest.TestCase):

    def setUp(self):

        self.pipeline = MockPipeline()

        self.engine = HybridRepairEngine(
            self.pipeline
        )

        self.source = "Your subscription will renew."
        self.target = "Ihr Abonnement wird neu gestartet."

    def assess(self):

        return self.engine.assess(
            "1", self.source, self.target, "de"
        )

    def test_supported_proposal(self):

        result = self.assess()

        self.assertEqual(result["status"], "proposed")

        self.assertIn(
            "erneuert",
            result["proposal"]
        )

    def test_original_preserved(self):

        result = self.assess()

        self.assertEqual(
            result["final_translation"],
            self.target
        )

    def test_human_control(self):

        self.assertTrue(
            self.assess()["review_required"]
        )

    def test_semantic_regression(self):

        self.pipeline.neural = MockNeural(
            before=0.9, after=0.5
        )

        self.assertEqual(
            self.assess()["status"],
            "rejected"
        )

    def test_new_signal(self):

        self.pipeline.new_signal = True

        self.assertEqual(
            self.assess()["status"],
            "rejected"
        )

    def test_unsupported_domain(self):

        self.pipeline.base.domain = "legal"

        self.assertEqual(
            self.assess()["status"],
            "no_supported_proposal"
        )

    def test_neural_disabled(self):

        self.pipeline.enable_neural = False

        result = self.assess()

        self.assertIsNone(
            result["similarity_after"]
        )

    def test_unsupported_repair(self):

        result = self.engine.assess(
            "2",
            "Save the document.",
            "Belgeyi kaydedin.",
            "tr"
        )

        self.assertIsNone(result["proposal"])

    def test_invalid_tolerance(self):

        with self.assertRaises(ValueError):
            HybridRepairEngine(
                self.pipeline,
                max_similarity_drop=-1
            )


if __name__ == "__main__":
    unittest.main()
