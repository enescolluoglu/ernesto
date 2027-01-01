import unittest
from unittest.mock import Mock, patch
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from fastapi import FastAPI
from fastapi.testclient import TestClient
from ernesto_api_review import make_router


class ReviewAPI(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        p = patch("ernesto_api_review.ROOT", self.root)
        p.start()
        self.addCleanup(p.stop)
        self.engine = Mock()
        issue = dict(segment_id="S", category="Design", subcategory="Markup",
                     detector="structural_rule", domain="software",
                     original_signal="Placeholder mismatch")
        self.engine.run.return_value = {"issues": [issue, issue]}
        app = FastAPI()
        app.include_router(make_router(lambda: self.engine, Lock(), lambda s: None))
        self.c = TestClient(app)
        self.addCleanup(self.c.close)
        self.batch = {"segments": [dict(segment_id="S", source="Hi {name}",
                                       target="Merhaba", language="tr")]}
        r = self.c.post("/v1/reviews", json=self.batch)
        self.assertEqual(r.status_code, 201)
        self.data = r.json()
        self.url = "/v1/reviews/" + self.data["review_id"]
        self.payload = dict(finding_id=next(iter(self.data["findings"])),
                            reviewer="Test", reason="Missing placeholder",
                            decision="confirmed", severity="major", expected_revision=0)

    def send(self, **changes):
        return self.c.post(self.url+"/decisions", json={**self.payload, **changes})

    def test_consolidation(self):
        self.assertEqual(self.data["summary"]["pending"], 1)

    def test_persistence(self):
        self.assertEqual(self.send().status_code, 200)
        self.assertEqual(self.c.get(self.url).json()["revision"], 1)
        self.assertEqual(self.c.get(self.url+"/summary").json()["confirmed"], 1)

    def test_retry(self):
        self.send()
        self.assertEqual(self.send().status_code, 409)
        self.assertEqual(len(self.c.get(self.url+"/history").json()), 1)

    def test_revision(self):
        self.send(decision="deferred", severity=None)
        self.send(expected_revision=1, decision="rejected", severity=None)
        d = self.c.get(self.url).json()
        self.assertEqual(d["summary"]["rejected"], 1)
        self.assertEqual([e["decision"] for e in d["history"]], ["deferred","rejected"])

    def test_severity(self):
        self.assertEqual(self.send(severity=None).status_code, 422)
        self.assertEqual(self.send(decision="rejected").status_code, 422)

    def test_reason(self):
        self.assertEqual(self.send(reason="  ").status_code, 422)

    def test_unknown(self):
        self.assertEqual(self.send(finding_id="0"*64).status_code, 404)

    def test_isolation(self):
        self.send()
        other = self.c.post("/v1/reviews", json=self.batch).json()
        self.assertNotEqual(other["review_id"], self.data["review_id"])
        self.assertEqual(other["revision"], 0)

    def test_corrupt(self):
        (self.root/self.data["review_id"]/"session.json").write_text("{}")
        self.assertEqual(self.send().status_code, 500)
