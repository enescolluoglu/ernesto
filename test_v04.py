import unittest,json
from pathlib import Path
from ernesto_v04 import validate,propose,repair,signature
class RepairChecks(unittest.TestCase):
    def test_renew(self): self.assertEqual(propose('Renew now.','Jetzt neu gestartet.','de','software'),'Jetzt erneuert.')
    def test_domain(self): self.assertEqual(propose('Renew now.','Jetzt neu gestartet.','de','unknown'),'Jetzt neu gestartet.')
    def test_number(self): self.assertFalse(validate('Retry in 15 minutes.','Innerhalb von 15 Minuten.','In 5 Minuten.','de','software')[0])
    def test_placeholder(self): self.assertFalse(validate('Renew {name}.','{name} yeniden başlatılacaktır.','yenilenecektir.','tr','software')[0])
    def test_brand(self): self.assertFalse(validate('Renew NovaPlan.','NovaPlan yeniden başlatılacaktır.','yenilenecektir.','tr','software')[0])
    def test_no_improvement(self): self.assertFalse(validate('Renew now.','Jetzt erneuert.','Nun erneuert.','de','software')[0])
    def test_new_signal(self): self.assertFalse(validate('Renew after upgrade.','neu gestartet','upgrade','de','software')[0])
    def test_pilot(self):
        data=json.loads(Path(__file__).with_name('pilot.json').read_text()); rows=list(repair(data,'software'))
        self.assertEqual([r['id'] for r in rows if r['repair_status']=='Proposed'],[21,81,85]); self.assertEqual([r['final_translation'] for r in rows],[x['after'] for x in data])
    def test_unchanged(self): self.assertFalse(validate('Renew now.','neu gestartet','neu gestartet','de','software')[0])
    def test_duplicate(self): self.assertNotEqual(signature('{x} {x}'),signature('{x}'))
