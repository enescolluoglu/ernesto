import unittest
from ernesto_v06 import assess_segment


class HybridIntegrationTests(unittest.TestCase):

    def test_structural_integration(self):
        issues = assess_segment(
            "1",
            "Hello {name}",
            "Merhaba",
            "tr"
        )
        self.assertTrue(any(
            i.detector == "structural_rule"
            for i in issues
        ))

    def test_multiple_engines(self):
        issues = assess_segment(
            "2",
            "Open CloudBox and move {count} files.",
            "Open CloudDesk ve dosyaları taşıyın.",
            "tr",
            "software"
        )
        detectors = {i.detector for i in issues}

        self.assertIn("english_residue", detectors)
        self.assertIn("structural_rule", detectors)

    def test_semantic_preserved(self):
        issues = assess_segment(
            "3",
            "Your subscription will renew.",
            "Aboneliğiniz yeniden başlatılacaktır.",
            "tr",
            "software"
        )
        self.assertTrue(any(
            i.detector == "semantic_rule"
            for i in issues
        ))

    def test_clean_translation(self):
        issues = assess_segment(
            "4",
            "Open CloudBox.",
            "CloudBox'ı açın.",
            "tr"
        )
        self.assertEqual(issues, [])

    def test_human_control(self):
        issues = assess_segment(
            "5",
            "Wait 15 minutes.",
            "50 dakika bekleyin.",
            "tr"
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
