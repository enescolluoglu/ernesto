import unittest

from ernesto_polarity import (
    assess_polarity,
    find_markers
)


class PolarityTests(unittest.TestCase):

    def test_turkish_reversal(self):
        self.assertTrue(assess_polarity(
            "Do not delete the account.",
            "Hesabı silin.", "tr"
        ))

    def test_german_reversal(self):
        self.assertTrue(assess_polarity(
            "Do not delete the account.",
            "Löschen Sie das Konto.", "de"
        ))

    def test_french_reversal(self):
        self.assertTrue(assess_polarity(
            "Do not delete the account.",
            "Supprimez le compte.", "fr"
        ))

    def test_spanish_reversal(self):
        self.assertTrue(assess_polarity(
            "Do not delete the account.",
            "Elimine la cuenta.", "es"
        ))

    def test_italian_reversal(self):
        self.assertTrue(assess_polarity(
            "Do not delete the account.",
            "Elimina l'account.", "it"
        ))

    def test_correct_turkish(self):
        self.assertFalse(assess_polarity(
            "Do not delete the account.",
            "Hesabı silmeyin.", "tr"
        ))

    def test_correct_german(self):
        self.assertFalse(assess_polarity(
            "Do not delete the account.",
            "Löschen Sie das Konto nicht.", "de"
        ))

    def test_correct_french(self):
        self.assertFalse(assess_polarity(
            "Do not delete the account.",
            "Ne supprimez pas le compte.", "fr"
        ))

    def test_correct_spanish(self):
        self.assertFalse(assess_polarity(
            "Do not delete the account.",
            "No elimine la cuenta.", "es"
        ))

    def test_correct_italian(self):
        self.assertFalse(assess_polarity(
            "Do not delete the account.",
            "Non eliminare l'account.", "it"
        ))

    def test_added_negation(self):
        self.assertTrue(assess_polarity(
            "Delete the account.",
            "Hesabı silmeyin.", "tr"
        ))

    def test_positive_translation(self):
        self.assertFalse(assess_polarity(
            "Save the file.",
            "Dosyayı kaydedin.", "tr"
        ))

    def test_contraction(self):
        self.assertTrue(find_markers(
            "Don't delete the file.", "en"
        ))

    def test_human_review(self):
        issues = assess_polarity(
            "Never share the password.",
            "Şifreyi paylaşın.", "tr"
        )
        self.assertTrue(issues[0].review_required)

    def test_unsupported_language(self):
        with self.assertRaises(ValueError):
            find_markers("Example", "xx")


if __name__ == "__main__":
    unittest.main()
