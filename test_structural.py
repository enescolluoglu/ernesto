import unittest

from ernesto_structural import (
    assess_structure,
    check_tag_nesting
)


class StructuralTests(unittest.TestCase):

    def signals(self, source, target):
        return {
            issue.signal
            for issue in assess_structure(source, target)
        }

    def test_correct_placeholder(self):
        self.assertEqual(
            self.signals(
                "Hello {name}",
                "Merhaba {name}"
            ),
            set()
        )

    def test_missing_placeholder(self):
        self.assertIn(
            "Placeholder mismatch",
            self.signals("Hello {name}", "Merhaba")
        )

    def test_changed_placeholder(self):
        self.assertIn(
            "Placeholder mismatch",
            self.signals(
                "Hello {name}",
                "Merhaba {username}"
            )
        )

    def test_added_placeholder(self):
        self.assertIn(
            "Placeholder mismatch",
            self.signals(
                "Hello",
                "Merhaba {name}"
            )
        )

    def test_repeated_placeholder(self):
        self.assertIn(
            "Placeholder mismatch",
            self.signals(
                "{name}, {name}",
                "{name}"
            )
        )

    def test_reordered_placeholders(self):
        self.assertEqual(
            self.signals(
                "{sender} to {recipient}",
                "{recipient}, {sender}"
            ),
            set()
        )

    def test_printf_placeholder(self):
        self.assertIn(
            "Placeholder mismatch",
            self.signals(
                "Hello %s",
                "Merhaba %d"
            )
        )

    def test_correct_tags(self):
        self.assertEqual(
            self.signals(
                "<b>Save</b>",
                "<b>Kaydet</b>"
            ),
            set()
        )

    def test_missing_tag(self):
        self.assertIn(
            "Tag mismatch",
            self.signals(
                "<b>Save</b>",
                "<b>Kaydet"
            )
        )

    def test_invalid_nesting(self):
        self.assertFalse(
            check_tag_nesting(
                "<b><i>Text</b></i>"
            )
        )

    def test_nesting_signal(self):
        self.assertIn(
            "Invalid tag nesting",
            self.signals(
                "<b><i>Save</i></b>",
                "<b><i>Kaydet</b></i>"
            )
        )

    def test_void_tag(self):
        self.assertTrue(
            check_tag_nesting("<br>")
        )

    def test_numeric_change(self):
        self.assertIn(
            "Numeric mismatch",
            self.signals(
                "Wait 15 minutes",
                "50 dakika bekleyin"
            )
        )

    def test_correct_numbers(self):
        self.assertEqual(
            self.signals(
                "Wait 15 minutes",
                "15 dakika bekleyin"
            ),
            set()
        )

    def test_url_change(self):
        self.assertIn(
            "URL mismatch",
            self.signals(
                "Visit https://example.com",
                "https://example.org adresine gidin"
            )
        )

    def test_email_change(self):
        self.assertIn(
            "Email mismatch",
            self.signals(
                "Email help@example.com",
                "help@example.org adresine yazın"
            )
        )

    def test_product_change(self):
        self.assertIn(
            "Product name mismatch",
            self.signals(
                "Open CloudBox",
                "CloudDesk uygulamasını açın"
            )
        )

    def test_product_suffix(self):
        self.assertEqual(
            self.signals(
                "Open CloudBox",
                "CloudBox'ı açın"
            ),
            set()
        )

    def test_protected_numbers(self):
        self.assertEqual(
            self.signals(
                "Open {item1}",
                "{item1} öğesini açın"
            ),
            set()
        )

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            assess_structure(None, "Text")


if __name__ == "__main__":
    unittest.main()
