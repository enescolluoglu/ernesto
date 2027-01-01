import unittest
from ernesto_v06 import (
    assess_segment,
    assess_dataset,
    QualityIssue
)


class QualityModelTests(unittest.TestCase):

    def test_correct_translation(self):
        issues = assess_segment(
            "1", "Save your settings.",
            "Ayarlarınızı kaydedin.", "tr"
        )
        self.assertEqual(issues, [])

    def test_untranslated(self):
        issues = assess_segment(
            "2", "Save your settings.",
            "Save your settings.", "tr"
        )
        self.assertEqual(
            issues[0].category, "Accuracy"
        )
        self.assertEqual(
            issues[0].subcategory, "Untranslated"
        )

    def test_semantic_mismatch(self):
        issues = assess_segment(
            "3", "Your subscription will renew.",
            "Aboneliğiniz yeniden başlatılacaktır.",
            "tr", "software"
        )
        self.assertTrue(any(
            issue.subcategory == "Mistranslation"
            for issue in issues
        ))

    def test_human_review(self):
        issues = assess_segment(
            "4", "Open your account.",
            "Open your account.", "tr"
        )
        self.assertTrue(issues[0].review_required)

    def test_severity_unassigned(self):
        issues = assess_segment(
            "5", "Save your settings.",
            "Save your settings.", "tr"
        )
        self.assertIsNone(issues[0].severity)

    def test_serialization(self):
        issues = assess_segment(
            "6", "Save your settings.",
            "Save your settings.", "tr"
        )
        self.assertIsInstance(
            issues[0], QualityIssue
        )
        self.assertIsInstance(
            issues[0].to_dict(), dict
        )

    def test_empty_dataset(self):
        with self.assertRaises(ValueError):
            assess_dataset([])

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            assess_segment(
                "7", "", "Test", "tr"
            )

    def test_unsupported_language(self):
        with self.assertRaises(ValueError):
            assess_segment(
                "8", "Save", "Test", "xx"
            )

    def test_original_preserved(self):
        target = "Save your settings."
        issues = assess_segment(
            "9", target, target, "tr"
        )
        self.assertEqual(
            issues[0].target, target
        )
        self.assertEqual(
            issues[0].status, "candidate"
        )


if __name__ == "__main__":
    unittest.main()
