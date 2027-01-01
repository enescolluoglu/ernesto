"""ERNESTO — Turkish negative future regression tests."""

import unittest

from ernesto_polarity import (
    assess_polarity,
    find_markers
)


class TurkishNegationTests(unittest.TestCase):

    def test_original_false_positive(self):
        self.assertFalse(assess_polarity(
            "Your subscription will not be renewed automatically.",
            "Aboneliğiniz otomatik olarak yenilenmeyecektir.",
            "tr"
        ))

    def test_actual_reversal(self):
        self.assertTrue(assess_polarity(
            "Your subscription will not be renewed automatically.",
            "Aboneliğiniz otomatik olarak yenilenecektir.",
            "tr"
        ))

    def test_negative_future(self):
        self.assertTrue(find_markers(
            "Hesabınız silinmeyecek.", "tr"
        ))

    def test_negative_future_formal(self):
        self.assertTrue(find_markers(
            "İşlem yapılmayacaktır.", "tr"
        ))

    def test_first_person(self):
        self.assertTrue(find_markers(
            "Bilgilerinizi paylaşmayacağım.", "tr"
        ))

    def test_first_person_plural(self):
        self.assertTrue(find_markers(
            "Verilerinizi silmeyeceğiz.", "tr"
        ))

    def test_second_person(self):
        self.assertTrue(find_markers(
            "Bu özelliği kullanmayacaksın.", "tr"
        ))

    def test_second_person_plural(self):
        self.assertTrue(find_markers(
            "Bildirim almayacaksınız.", "tr"
        ))

    def test_third_person_plural(self):
        self.assertTrue(find_markers(
            "Dosyalar silinmeyecekler.", "tr"
        ))

    def test_uppercase(self):
        self.assertTrue(find_markers(
            "İŞLEM GERÇEKLEŞTİRİLMEYECEKTİR.", "tr"
        ))

    def test_positive_future(self):
        self.assertFalse(find_markers(
            "Aboneliğiniz yenilenecektir.", "tr"
        ))

    def test_payment_noun(self):
        self.assertFalse(find_markers(
            "Ödeme başarıyla tamamlandı.", "tr"
        ))

    def test_update_noun(self):
        self.assertFalse(find_markers(
            "Güncelleme hazır.", "tr"
        ))

    def test_application_noun(self):
        self.assertFalse(find_markers(
            "Uygulama açıldı.", "tr"
        ))

    def test_added_negative_future(self):
        self.assertTrue(assess_polarity(
            "Your account will be deleted.",
            "Hesabınız silinmeyecektir.",
            "tr"
        ))

    def test_marker_evidence(self):
        self.assertIn(
            "yenilenmeyecektir",
            find_markers(
                "Aboneliğiniz yenilenmeyecektir.",
                "tr"
            )
        )


if __name__ == "__main__":
    unittest.main()
