import unittest
from collections import Counter
from ernesto_final_probe import generate_probe, LANGS
from ernesto_research_corpus import generate

class ProbeTests(unittest.TestCase):
    def test_count(self):
        self.assertEqual(len(generate_probe()),100)
    def test_sources(self):
        self.assertEqual(len({r["source"] for r in generate_probe()}),10)
    def test_unique_ids(self):
        self.assertEqual(len({r["id"] for r in generate_probe()}),100)
    def test_balance(self):
        self.assertEqual(set(Counter((r["language"],r["expected_error"]) for r in generate_probe()).values()),{10})
    def test_no_overlap(self):
        self.assertFalse({r["source"] for r in generate_probe()}&{r["source"] for r in generate()})
    def test_contrasts(self):
        groups={}
        for r in generate_probe():groups.setdefault((r["group"],r["language"]),set()).add(r["target"])
        self.assertEqual(len(groups),50)
        self.assertTrue(all(len(v)==2 for v in groups.values()))
    def test_provisional(self):
        self.assertTrue(all(r["annotation_status"].startswith("provisional") for r in generate_probe()))
if __name__=="__main__":unittest.main()
