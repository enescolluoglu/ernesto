import unittest

from ernesto_morphology import (
    contains_variant,
    match_term,
    expand_term
)

from ernesto_terminology import (
    load_termbase,
    assess_terminology
)


class MorphologyTests(unittest.TestCase):

    def test_turkish_subscription(self):
        self.assertTrue(contains_variant(
            "Aboneliğinizin süresi doldu.",
            "abonelik", "tr"
        ))

    def test_turkish_password(self):
        self.assertTrue(contains_variant(
            "Şifrenizi girin.",
            "şifre", "tr"
        ))

    def test_turkish_uppercase(self):
        self.assertTrue(contains_variant(
            "ŞİFRENİZİ GİRİN",
            "şifre", "tr"
        ))

    def test_german_plural(self):
        self.assertTrue(contains_variant(
            "Ihre Abonnements",
            "Abonnement", "de"
        ))

    def test_french_plural(self):
        self.assertTrue(contains_variant(
            "Vos abonnements",
            "abonnement", "fr"
        ))

    def test_spanish_plural(self):
        self.assertTrue(contains_variant(
            "Sus suscripciones",
            "suscripción", "es"
        ))

    def test_italian_plural(self):
        self.assertTrue(contains_variant(
            "I tuoi abbonamenti",
            "abbonamento", "it"
        ))

    def test_english_plural(self):
        self.assertTrue(contains_variant(
            "Your subscriptions",
            "subscription", "en"
        ))

    def test_unrelated_word(self):
        self.assertFalse(contains_variant(
            "CloudBox", "abonelik", "tr"
        ))

    def test_match_evidence(self):
        self.assertIn(
            "aboneliğinizin",
            match_term(
                "Aboneliğinizin süresi doldu.",
                "abonelik", "tr"
            )
        )

    def test_unknown_language(self):
        self.assertEqual(
            expand_term("test", "xx"),
            ("test",)
        )

    def test_terminology_integration(self):
        termbase = load_termbase(
            "config/termbase.json"
        )

        issues = assess_terminology(
            "Your subscription has expired.",
            "Aboneliğinizin süresi doldu.",
            "tr",
            "software",
            termbase
        )

        self.assertEqual(issues, [])

    def test_forbidden_inflection(self):
        termbase = load_termbase(
            "config/termbase.json"
        )

        issues = assess_terminology(
            "The trial ends.",
            "Davanın sonu geldi.",
            "tr",
            "software",
            termbase
        )

        self.assertTrue(any(
            i.signal == "Forbidden terminology"
            for i in issues
        ))


if __name__ == "__main__":
    unittest.main()
