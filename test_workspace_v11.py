import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi import FastAPI
from fastapi.testclient import TestClient
from ernesto_workspace import WorkspaceFront, read_aggregate, ROOT

class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        app=FastAPI()
        @app.get("/v1/example")
        def example(): return {"delegated":True}
        assets=ROOT/"workspace_ui"
        if not assets.is_dir():assets=ROOT
        self.client=TestClient(WorkspaceFront(app,assets),base_url="http://127.0.0.1:8000")
    def test_shell(self):
        r=self.client.get("/")
        self.assertEqual(r.status_code,200)
        self.assertIn("ERNESTO",r.text)
    def test_assets(self):
        for path in ("/workspace/app.js","/workspace/style.css"):
            r=self.client.get(path)
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.headers["cache-control"],"no-store")
    def test_brand_asset(self):
        r=self.client.get("/workspace/ernesto-mark.png")
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.headers["content-type"],"image/png")
        self.assertTrue(r.content.startswith(bytes.fromhex("89504e470d0a1a0a")))
        self.assertEqual(r.headers["cache-control"],"no-store")
        self.assertEqual(r.headers["x-content-type-options"],"nosniff")
        self.assertIn("/workspace/ernesto-mark.png", self.client.get("/").text)
    def test_brand_asset_head_and_policy(self):
        url="/workspace/ernesto-mark.png"
        self.assertEqual(self.client.head(url).status_code,200)
        self.assertEqual(self.client.post(url).status_code,405)
        self.assertEqual(self.client.get(url,headers={"Host":"example.org"}).status_code,400)
        self.assertEqual(self.client.get(url,headers={"Origin":"https://example.org"}).status_code,403)
    def test_csp(self):
        r=self.client.get("/")
        self.assertIn("frame-ancestors 'none'",r.headers["content-security-policy"])
        self.assertNotIn("unsafe-inline",r.headers["content-security-policy"])
    def test_host(self):
        self.assertEqual(self.client.get("/",headers={"Host":"example.org"}).status_code,400)
    def test_cross_origin(self):
        self.assertEqual(self.client.get("/",headers={"Origin":"https://example.org"}).status_code,403)
    def test_delegates(self):
        self.assertTrue(self.client.get("/v1/example").json()["delegated"])
    def test_method(self):
        self.assertEqual(self.client.post("/").status_code,405)
    def test_aggregate_privacy(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"research/academic_v10/checkpoint_x"
            p.mkdir(parents=True)
            metric={"n":100,"precision":0.7,"recall":0.8,"f1":0.75,"source":"PRIVATE"}
            (p/"CHECKPOINT_SUMMARY.json").write_text(json.dumps({"new_probe_original":{"overall":{"hybrid_fixed":metric,"hybrid_calibrated":metric}},"private":"PRIVATE"}))
            r=read_aggregate(tmp)
            self.assertEqual(len(r["results"]),2)
            self.assertNotIn("PRIVATE",json.dumps(r))
if __name__=="__main__":unittest.main()
