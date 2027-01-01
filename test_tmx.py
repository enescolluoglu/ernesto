import unittest
from unittest.mock import Mock
from ernesto_tmx import parse, analyze

def tuv(lang, text):
    return f'<tuv xml:lang="{lang}"><seg>{text}</seg></tuv>'

def unit(*v, attrs=""):
    return f"<tu {attrs}>"+ "".join(v)+"</tu>"

def read(*units, source="en"):
    return parse((f'<tmx version="1.4"><header srclang="{source}"/><body>'
        + "".join(units)+"</body></tmx>").encode(), {"tr","de","it","fr","es"})

EN=tuv("en","Save")
TR=tuv("tr-TR","Kaydet")
DE=tuv("de-DE","Speichern")
ALT=tuv("tr-TR","Sakla")

def fake():
    e=Mock()
    e.assess.return_value=[]
    return e

class TMXTests(unittest.TestCase):
    def test_multilingual(self):
        self.assertEqual(len(read(unit(EN,TR,DE))),2)
    def test_locale(self):
        self.assertEqual(read(unit(EN,TR))[0]["language"],"tr")
    def test_override(self):
        self.assertEqual(read(unit(EN,TR,attrs='srclang="en"'),source="de")[0]["status"],"pending")
    def test_all(self):
        self.assertEqual(read(unit(EN,TR),source="*all*")[0]["status"],"pending")
    def test_all_ambiguity(self):
        self.assertEqual(read(unit(EN,tuv("en-US","Save"),TR),source="*all*")[0]["status"],"unsupported_source")
    def test_missing(self):
        r=read(unit(EN),unit(EN,tuv("tr","")))
        e=fake()
        self.assertEqual(analyze(r,e)["counts"],{"missing_target":2})
        e.assess.assert_not_called()
    def test_inline(self):
        self.assertEqual(read(unit(EN,tuv("tr",'<ph x="1"/>')))[0]["status"],"unsupported_inline")
    def test_language(self):
        self.assertEqual(read(unit(EN,tuv("ja","保存")))[0]["status"],"unsupported_language")
    def test_duplicate_variant(self):
        with self.assertRaises(ValueError): read(unit(EN,TR,TR))
    def test_dtd(self):
        with self.assertRaisesRegex(ValueError,"DTD"): parse(b'<!DOCTYPE tmx><tmx/>',{"tr"})
    def test_bad_version(self):
        with self.assertRaises(ValueError): parse(b'<tmx version="1.3"/>',{"tr"})
    def test_conflict(self):
        r=analyze(read(unit(EN,TR),unit(EN,ALT)),fake())
        self.assertEqual(len(r["consistency_candidates"]),1)
        self.assertEqual(r["counts"],{"review_required":2})
        self.assertIsNone(r["confirmed_errors"])
    def test_duplicates_not_conflicts(self):
        r=analyze(read(unit(EN,TR),unit(EN,TR)),fake())
        self.assertEqual(r["duplicate_groups"],1)
        self.assertFalse(r["consistency_candidates"])
    def test_locale_isolation(self):
        r=analyze(read(unit(EN,TR),unit(EN,tuv("tr","Sakla"))),fake())
        self.assertFalse(r["consistency_candidates"])
    def test_engine(self):
        e=fake()
        analyze(read(unit(EN,TR)),e)
        e.assess.assert_called_once_with("1:1","Save","Kaydet","tr")
