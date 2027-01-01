import unittest
from copy import deepcopy

from ernesto_terminology import (
    load_termbase,
    assess_terminology,
    validate_termbase,
    contains_term
)


class TerminologyTests(unittest.TestCase):

    def setUp(self):
        self.termbase = load_termbase(
            "config/termbase.json"
        )

    def assess(self, source, target,
               language="tr", domain="software"):

        return assess_terminology(
            source, target,
            language, domain,
            self.termbase
        )

    def test_approved_term(self):
        self.assertEqual(
            self.assess(
                "Your subscription",
                "Aboneliğiniz"
            ),
            []
        )

    def test_forbidden_term(self):
        issues = self.assess(
            "The trial ends",
            "Dava sona eriyor"
        )

        self.assertEqual(
            issues[0].signal,
            "Forbidden terminology"
        )

    def test_missing_approved_term(self):
        issues = self.assess(
            "Enter your password",
            "Bilgilerinizi girin"
        )

        self.assertEqual(
            issues[0].signal,
            "Approved term not found"
        )

    def test_domain_awareness(self):
        self.assertEqual(
            self.assess(
                "The trial ends",
                "Dava sona eriyor",
                domain="legal"
            ),
            []
        )

    def test_case_insensitive(self):
        self.assertTrue(
            contains_term("PASSWORD", "password")
        )

    def test_word_boundary(self):
        self.assertFalse(
            contains_term("trials", "trial")
        )

    def test_german(self):
        self.assertEqual(
            self.assess(
                "The trial ends",
                "Die Testphase endet",
                language="de"
            ),
            []
        )

    def test_french(self):
        issues = self.assess(
            "The trial ends",
            "Le procès se termine",
            language="fr"
        )

        self.assertTrue(issues)

    def test_human_review(self):
        issues = self.assess(
            "The trial ends",
            "Dava sona eriyor"
        )

        self.assertTrue(
            issues[0].review_required
        )

    def test_duplicate_ids(self):
        data = deepcopy(self.termbase)
        data["terms"].append(data["terms"][0])

        with self.assertRaises(ValueError):
            validate_termbase(data)

    def test_conflicting_terms(self):
        data = deepcopy(self.termbase)

        entry = data["terms"][0]["translations"]["tr"]
        entry["forbidden"] = ["abonelik"]

        with self.assertRaises(ValueError):
            validate_termbase(data)

    def test_unsupported_language(self):
        self.assertEqual(
            self.assess(
                "The trial ends",
                "Text",
                language="ja"
            ),
            []
        )


if __name__ == "__main__":
    unittest.main()
