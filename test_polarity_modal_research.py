import unittest

from ernesto_polarity_dev import (
    find_markers,
    assess_polarity
)


class ModalNegationTests(unittest.TestCase):

    def test_cannot(self):
        self.assertIn(
            "cannot",
            find_markers("You cannot export.", "en")
        )

    def test_turkish_ability_negation(self):
        for form in [
            "aktaramazsınız",
            "aktaramam",
            "aktaramayız",
            "silemezsiniz",
            "kaydedemezsiniz",
            "gönderemez"
        ]:
            with self.subTest(form=form):
                self.assertTrue(find_markers(form, "tr"))

    def test_positive_forms(self):
        for form in [
            "aktarabilirsiniz",
            "silebilirsiniz",
            "kaydedebilirsiniz",
            "namaz"
        ]:
            with self.subTest(form=form):
                self.assertFalse(find_markers(form, "tr"))

    def test_correct_translation(self):
        self.assertFalse(assess_polarity(
            "You cannot export the file.",
            "Dosyayı dışa aktaramazsınız.",
            "tr"
        ))

    def test_reversal(self):
        self.assertTrue(assess_polarity(
            "You cannot export the file.",
            "Dosyayı dışa aktarabilirsiniz.",
            "tr"
        ))


if __name__ == "__main__":
    unittest.main()
