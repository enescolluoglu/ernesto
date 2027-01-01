import unittest
from ernesto_coverage_dev import source_units, target_units, coverage, flag, choose_threshold
from ernesto_academic import metrics

class CoverageTests(unittest.TestCase):
    def test_source_split(self):
        self.assertEqual(source_units("Store the report and preserve its access rights."),["Store the report","preserve its access rights."])
    def test_simple_abstain(self):
        self.assertEqual(source_units("Save the file."),[])
    def test_short_list_abstain(self):
        self.assertEqual(source_units("Select red and blue."),[])
    def test_target_split(self):
        self.assertEqual(len(target_units("Datei speichern und Zugriffsrechte erhalten.","de")),3)
    def test_min_max_missing(self):
        def sim(s,t):return 0.92 if s.startswith("Store") else 0.3
        r=coverage("Store the report and preserve its access rights.","Rapport speichern.","de",sim)
        self.assertTrue(r["eligible"])
        self.assertEqual(r["coverage"],0.3)
        self.assertTrue(flag(r,0.5))
    def test_clean_no_flag(self):
        r=coverage("Store the report and preserve its access rights.","Bericht speichern und Rechte erhalten.","de",lambda s,t:.9)
        self.assertFalse(flag(r,.65))
    def test_disabled(self):
        self.assertFalse(flag({"eligible":True,"coverage":0.05},None))
    def test_abstention(self):
        r=coverage("Save the file.","Dosyayı kaydet.","tr",lambda s,t:0)
        self.assertFalse(flag(r,.75))
    def test_invalid_score(self):
        with self.assertRaises(ValueError):
            coverage("Store the report and preserve its access rights.","Datei speichern.","de",lambda s,t:float("nan"))
    def test_calibration_only(self):
        with self.assertRaises(ValueError):
            choose_threshold([{"split":"challenge"}],metrics)
    def test_threshold_selection(self):
        rows=[dict(split="calibration",category="omission",expected_error=g,coverage_result={"eligible":True,"coverage":v}) for g,v in [(True,.4),(False,.8)]]
        selected,_=choose_threshold(rows,metrics)
        self.assertEqual(selected,.45)
    def test_disable_on_no_coverage(self):
        rows=[dict(split="calibration",category="omission",expected_error=g,coverage_result={"eligible":False,"coverage":None}) for g in [True,False]]
        selected,_=choose_threshold(rows,metrics)
        self.assertIsNone(selected)

if __name__=="__main__":unittest.main()
