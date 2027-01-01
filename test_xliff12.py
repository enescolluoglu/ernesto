import unittest
from unittest.mock import Mock
from ernesto_xliff12 import parse,analyze

def read(body):
    return parse(('<xliff xmlns="urn:oasis:names:tc:xliff:document:1.2" version="1.2">'
        '<file source-language="en" target-language="tr-TR"><body>'+body+
        '</body></file></xliff>').encode(),{"tr"})

U='<trans-unit id="1"><source>Save</source><target>Kaydet</target></trans-unit>'

class Xliff12Tests(unittest.TestCase):
    def test_locale(self):
        self.assertEqual(read(U)[0]["language"],"tr")
    def test_missing(self):
        self.assertEqual(read(U.replace("<target>Kaydet</target>",""))[0]["status"],"missing_target")
    def test_group(self):
        e=Mock()
        analyze(read('<group translate="no">'+U+'</group>'),e)
        e.assess.assert_not_called()
    def test_duplicate(self):
        with self.assertRaises(ValueError): read(U+U)
    def test_inline(self):
        r=read(U.replace("Save",'Save<x id="1"/>'))
        self.assertEqual(r[0]["issues"][0]["detector"],"xliff_inline")
    def test_ph(self):
        self.assertEqual(read(U.replace("Save",'<ph id="u" equiv-text="X">abc</ph>!'))[0]["source"],"X!")
    def test_g(self):
        self.assertEqual(read(U.replace("Save",'A<g id="b">B</g>C'))[0]["source"],"ABC")
    def test_unknown(self):
        self.assertEqual(read(U.replace("Save","<mrk/>"))[0]["status"],"unsupported_inline")
    def test_seg(self):
        self.assertEqual(read(U.replace("<target>","<seg-source/><target>"))[0]["status"],"unsupported_segmentation")
    def test_wrong_version(self):
        with self.assertRaises(ValueError): parse(b'<xliff version="2.0"/>',{"tr"})
    def test_dtd(self):
        with self.assertRaisesRegex(ValueError,"DTD"): parse(b'<!DOCTYPE x><x/>',{"tr"})
    def test_language(self):
        self.assertEqual(read(U.replace("<target>",'<target xml:lang="ja">'))[0]["status"],"unsupported_language")
    def test_pipeline(self):
        e=Mock()
        e.assess.return_value=[]
        self.assertEqual(analyze(read(U),e)["counts"],{"no_flags":1})
        e.assess.assert_called_once_with("1:1","Save","Kaydet","tr")
