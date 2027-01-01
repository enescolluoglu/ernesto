import unittest,json
from pathlib import Path
from ernesto_v03 import detect,audit
class SemanticChecks(unittest.TestCase):
    def test_trial(self): self.assertTrue(detect('Your trial ends tomorrow','Ihr Prozess endet morgen','de','software'))
    def test_legal(self): self.assertFalse(detect('The court trial ends tomorrow','Der Prozess endet morgen','de','legal'))
    def test_correct_trial(self): self.assertFalse(detect('Your trial ends tomorrow','Ihre Testphase endet morgen','de','software'))
    def test_renew(self): self.assertTrue(detect('Your plan renews tomorrow','Planınız yarın yeniden başlatılacak','tr'))
    def test_correct_renew(self): self.assertFalse(detect('Your plan renews tomorrow','Planınız yarın yenilenecek','tr'))
    def test_time(self): self.assertTrue(detect('Retry in 5 hours','Versuchen Sie es innerhalb von 5 Stunden','de'))
    def test_within(self): self.assertFalse(detect('Retry within 5 hours','Versuchen Sie es innerhalb von 5 Stunden','de'))
    def test_upgrade(self): self.assertTrue(detect('Please upgrade now','Bitte jetzt upgrade','de'))
    def test_protected(self): self.assertFalse(detect('Please upgrade {upgrade}','Bitte aktualisieren {upgrade}','de'))
    def test_pilot(self):
        rows=list(audit(json.loads(Path(__file__).with_name('pilot.json').read_text()),'software'))
        self.assertEqual(len(rows),100)
        self.assertEqual([r['id'] for r in rows if r['status']=='Unflagged' and r['v03_status']=='Added'],[21,76,77,78,79,81,85])
if __name__=='__main__': unittest.main()
