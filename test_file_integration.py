import json
import unittest
from pathlib import Path
from threading import Lock
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ernesto_tbx import parse as tbx, GlossaryPipeline
from ernesto_jsonpo import parse_json,parse_po
from ernesto_files import prepare,analyze,review_report
from ernesto_api_files import make_router,persist
from ernesto_api_review import restore
from ernesto_secure import gateway

ROOT=Path(__file__).resolve().parent
LANGS=["tr","de","fr","es","it"]
CFG={"supported_languages":LANGS,"domain":"software"}
KEY="b"*64
AUTH={"X-API-Key":KEY}
GLOSSARY=(ROOT/"samples/tbx/ernesto_demo.tbx").read_bytes()
SOURCE=(ROOT/"samples/json/en.json").read_bytes()
TARGET=(ROOT/"samples/json/tr.json").read_bytes()
PO=(ROOT/"samples/po/ernesto_demo.po").read_bytes()
CSV=b"segment_id,source,target,language\n1,Workspace,Ofis,tr\n"

def fake():
    e=Mock()
    e.assess.return_value=[]
    return e


class FormatTests(unittest.TestCase):
    def test_tbx_3(self):
        self.assertEqual(tbx(GLOSSARY)[("tr","password")],{"parola","şifre"})
    def test_tbx_2(self):
        raw=b'<martif><text><body><termEntry><langSet xml:lang="en"><tig><term>Save</term></tig></langSet><langSet xml:lang="tr"><tig><term>Kaydet</term></tig></langSet></termEntry></body></text></martif>'
        self.assertEqual(tbx(raw),{("tr","save"):{"kaydet"}})
    def test_tbx_dtd(self):
        with self.assertRaises(ValueError):tbx(b'<!DOCTYPE tbx><tbx/>')
    def test_tbx_alternative(self):
        g=GlossaryPipeline(fake(),tbx(GLOSSARY))
        self.assertFalse(g.assess("S","Password","Şifre","tr"))
    def test_tbx_boundary(self):
        g=GlossaryPipeline(fake(),tbx(GLOSSARY))
        self.assertFalse(g.assess("S","Workspaces","Ofisler","tr"))
    def test_tbx_candidate(self):
        g=GlossaryPipeline(fake(),tbx(GLOSSARY))
        self.assertEqual(g.assess("S","Workspace","Ofis","tr")[0].to_dict()["detector"],"tbx_terminology")
    def test_json_missing_extra(self):
        rows=parse_json(SOURCE,TARGET,"tr")
        self.assertEqual(len(rows),7)
        self.assertEqual({r["key"]:r["status"] for r in rows}["/save"],"missing_target")
        self.assertEqual({r["key"]:r["status"] for r in rows}["/unexpected"],"extra_target")
    def test_json_pointer(self):
        r=parse_json(b'{"a/b":{"~":"x"}}',b'{}',"tr")
        self.assertEqual(r[0]["key"],"/a~1b/~0")
    def test_json_duplicate(self):
        with self.assertRaises(ValueError):parse_json(b'{"a":"x","a":"y"}',TARGET,"tr")
    def test_json_array(self):
        with self.assertRaises(ValueError):parse_json(b'{"a":["x"]}',TARGET,"tr")
    def test_po(self):
        r=parse_po(PO,"tr")
        self.assertEqual([x["status"] for x in r],["pending","pending","missing_target","fuzzy_review","unsupported_plural"])
        self.assertEqual(r[0]["context"],"button")
    def test_po_wrong_language(self):
        with self.assertRaises(ValueError):parse_po(PO,"de")
    def test_po_duplicate(self):
        with self.assertRaises(ValueError):parse_po(b'msgid "a"\nmsgstr "b"\n\nmsgid "a"\nmsgstr "c"',"tr")
    def test_po_multiline(self):
        r=parse_po(b'msgid ""\n"Hello "\n"world"\nmsgstr "Merhaba"',"tr")
        self.assertEqual(r[0]["source"],"Hello world")
    def test_common_report(self):
        r=analyze("csv",prepare("csv",CSV,LANGS,glossary=GLOSSARY),fake(),"software")
        self.assertEqual(r["counts"],{"review_required":1})
        self.assertEqual(len(review_report(r)["review_groups"]),1)
        self.assertIsNone(r["confirmed_errors"])
    def test_limit(self):
        with self.assertRaises(ValueError):prepare("csv",CSV,LANGS,max_rows=0)
    def test_language(self):
        with self.assertRaises(ValueError):prepare("json",TARGET,LANGS,"ja",SOURCE)
    def test_missing_source_file(self):
        with self.assertRaises(ValueError):prepare("json",TARGET,LANGS,"tr")
    def test_file_candidates(self):
        r=analyze("json",prepare("json",TARGET,LANGS,"tr",SOURCE),fake(),"software")
        report=review_report(r)
        self.assertEqual(len(report["issues"]),2)
    def test_persist(self):
        r=analyze("csv",prepare("csv",CSV,LANGS,glossary=GLOSSARY),fake(),"software")
        from uuid import UUID
        with TemporaryDirectory() as tmp,patch("ernesto_api_review.ROOT",Path(tmp)):
            ref=persist(r)
            self.assertEqual(restore(UUID(ref["review_id"])).summary()["pending"],1)


class FileAPITests(unittest.TestCase):
    def setUp(self):
        app=FastAPI()
        app.include_router(make_router(fake,Lock(),CFG))
        self.client=TestClient(gateway(app,KEY))
        self.addCleanup(self.client.close)

    def send(self,auth=AUTH,blob=CSV,kind="csv",**kwargs):
        return self.client.post("/v1/files/analyze",headers=auth,
                                data={"format":kind,**kwargs},files={"file":("../../not-written.csv",blob)})

    def test_unauthorized(self):
        self.assertEqual(self.send(auth={}).status_code,401)
    def test_authorized(self):
        self.assertEqual(self.send().json()["counts"],{"no_flags":1})
    def test_bad_xml(self):
        self.assertEqual(self.send(blob=b"<bad",kind="xliff12").status_code,422)
    def test_bad_json(self):
        self.assertEqual(self.send(blob=TARGET,kind="json",language="tr").status_code,422)
    def test_file_size(self):
        self.assertEqual(self.send(blob=b"x"*(2*1024*1024+1)).status_code,413)
    def test_glossary_upload(self):
        r=self.client.post("/v1/files/analyze",headers=AUTH,data={"format":"csv"},
                           files={"file":("in.csv",CSV),"glossary":("terms.tbx",GLOSSARY)})
        self.assertEqual(r.json()["counts"],{"review_required":1})
    def test_review_upload(self):
        with TemporaryDirectory() as tmp,patch("ernesto_api_review.ROOT",Path(tmp)):
            r=self.send(blob=b"segment_id,source,target,language\n1,Save,,tr\n",create_review="true")
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()["review"]["summary"]["pending"],1)
