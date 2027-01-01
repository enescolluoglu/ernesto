import json
import unittest
from pathlib import Path
from ernesto_v02 import audit, classify, render, CLEAR, EN, PART, COPY


class Checks(unittest.TestCase):
    def test_reordered(self):
        self.assertEqual(classify('Your payment failed.', 'The payment has failed.', 'fr')[0], EN)

    def test_copy(self):
        self.assertEqual(classify('Click here.', 'Click here.', 'de')[0], COPY)

    def test_command(self):
        self.assertEqual(classify('Save your work.', 'Save votre travail.', 'fr')[0], PART)

    def test_variable(self):
        self.assertEqual(classify('Move {count} files.', 'Mueve {count} archivos.', 'es')[0], CLEAR)

    def test_product(self):
        self.assertEqual(classify('Open CloudBox.', 'Apri CloudBox.', 'it')[0], CLEAR)

    def test_protected_only(self):
        self.assertEqual(classify('PayNest {name}', 'PayNest {name}', 'tr')[0], CLEAR)

    def test_allowlist(self):
        self.assertEqual(classify('Save Dashboard', 'Save Panosu', 'tr', ['Save'])[0], CLEAR)

    def test_link(self):
        self.assertEqual(classify('See the page.', 'Voir https://example.test/open/your/account', 'fr')[0], CLEAR)

    def test_known_blind_spot(self):
        self.assertEqual(classify('Please open the file.', 'Dosyayı open edin.', 'tr')[0], CLEAR)

    def test_supported_targets(self):
        with self.assertRaises(ValueError):
            classify('Your files', 'Your files', 'ja')

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            list(audit([{'error':'incomplete'}]))

    def test_escape(self):
        rows = list(audit([dict(source='Open page',after='<script>alert(1)</script>',lang='tr',after_flags=[])]))
        self.assertNotIn('<script>', render(rows))

    def test_pilot(self):
        rows = list(audit(json.loads(Path(__file__).with_name('pilot.json').read_text(encoding='utf8'))))
        self.assertEqual(len(rows), 100)
        self.assertEqual(sum(x['status']=='Prior' for x in rows), 27)
        self.assertEqual([x['id'] for x in rows if x['status']=='Added'], [6,7,8,10,25,26,27,28,29,30])


if __name__ == '__main__':
    unittest.main()
