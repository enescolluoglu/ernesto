import unittest
from unittest.mock import Mock
from ernesto_xliff20 import parse, analyze

S='<segment><source>Save</source><target>Kaydet</target></segment>'
def read(s=S,translate="yes",lang="tr-TR"):
    x=f'<xliff xmlns="urn:oasis:names:tc:xliff:document:2.0" version="2.0" srcLang="en" trgLang="{lang}"><file id="f"><group id="g" translate="{translate}"><unit id="u">{s}</unit></group></file></xliff>'
    return parse(x.encode(),{"tr"})

class Xliff20(unittest.TestCase):
    def test_multiple(self):
        a,b=read(S+S)
        self.assertNotEqual(a["segment_id"],b["segment_id"])
    def test_locale(self):
        self.assertEqual(read()[0]["language"],"tr")
    def test_missing(self):
        self.assertEqual(read(S.replace("<target>Kaydet</target>",""))[0]["status"],"missing_target")
    def test_locked(self):
        e=Mock()
        self.assertEqual(analyze(read(translate="no"),e)["counts"],{"locked":1})
        e.assess.assert_not_called()
    def test_duplicate(self):
        with self.assertRaises(ValueError):read((S+S).replace("<segment>",'<segment id="s">'))
    def test_ph(self):
        self.assertTrue(read(S.replace("Save",'Save<ph id="1"/>'))[0]["issues"])
    def test_pc(self):
        self.assertEqual(read(S.replace("Save",'A<pc id="b">B</pc>C'))[0]["source"],"ABC")
    def test_unsupported(self):
        self.assertEqual(read(S.replace("Save",'<sc id="1"/>'))[0]["status"],"unsupported_inline")
    def test_ignorable(self):
        self.assertEqual(len(read(S+"<ignorable><source> </source></ignorable>"+S)),2)
    def test_lang(self):
        self.assertEqual(read(lang="ja")[0]["status"],"unsupported_language")
    def test_dtd(self):
        with self.assertRaisesRegex(ValueError,"DTD"):parse(b"<!DOCTYPE x><x/>",{"tr"})
    def test_version(self):
        with self.assertRaises(ValueError):parse(b'<xliff version="1.2"/>',{"tr"})
    def test_engine(self):
        e=Mock()
        e.assess.return_value=[]
        r=analyze(read(),e)
        self.assertEqual(r["counts"],{"no_flags":1})
        e.assess.assert_called_once_with("1:1:1","Save","Kaydet","tr")
