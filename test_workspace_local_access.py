"""Local workspace access and gateway isolation tests."""
import secrets
import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient
from ernesto_secure import gateway
from ernesto_workspace import WorkspaceFront, ROOT


class LocalWorkspaceAccessTests(unittest.TestCase):

    def setUp(self):
        self.key = secrets.token_hex(32)
        app = FastAPI()

        @app.get("/v1/capabilities")
        def capabilities():
            return {"ready": True}

        @app.get("/v1/private")
        def private():
            return {"private": True}

        @app.post("/v1/analyze")
        def analyze(body: dict):
            return body

        self.secured = gateway(app, self.key)
        self.front = WorkspaceFront(
            self.secured,
            ROOT / "workspace_ui",
            local_key=self.key
        )
        self.client = TestClient(
            self.front,
            base_url="http://127.0.0.1:8000",
            client=("127.0.0.1", 50000)
        )
        self.addCleanup(self.client.close)
        self.headers = {
            "Sec-Fetch-Site": "same-origin",
            "X-Ernesto-Local": "1"
        }
        self.url = "/workspace/local/v1/capabilities"

    def test_local_capabilities(self):
        r = self.client.get(self.url, headers=self.headers)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["ready"])

    def test_direct_api_requires_key(self):
        self.assertEqual(
            self.client.get("/v1/capabilities").status_code, 401
        )

    def test_direct_authenticated_api(self):
        r = self.client.get(
            "/v1/capabilities",
            headers={"X-API-Key": self.key}
        )
        self.assertEqual(r.status_code, 200)

    def test_missing_local_headers(self):
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_cross_site(self):
        headers = dict(self.headers)
        headers["Sec-Fetch-Site"] = "cross-site"
        self.assertEqual(
            self.client.get(self.url, headers=headers).status_code, 403
        )

    def test_cross_origin(self):
        headers = dict(self.headers)
        headers["Origin"] = "https://example.org"
        self.assertEqual(
            self.client.get(self.url, headers=headers).status_code, 403
        )

    def test_untrusted_host(self):
        headers = dict(self.headers)
        headers["Host"] = "example.org"
        self.assertEqual(
            self.client.get(self.url, headers=headers).status_code, 400
        )

    def test_non_loopback_client(self):
        with TestClient(
            self.front,
            base_url="http://127.0.0.1:8000",
            client=("192.0.2.1", 50000)
        ) as c:
            self.assertEqual(
                c.get(self.url, headers=self.headers).status_code, 403
            )

    def test_route_allowlist(self):
        r = self.client.get(
            "/workspace/local/v1/private",
            headers=self.headers
        )
        self.assertEqual(r.status_code, 404)

    def test_method_allowlist(self):
        r = self.client.post(self.url, headers=self.headers)
        self.assertEqual(r.status_code, 404)

    def test_conflicting_key(self):
        headers = dict(self.headers)
        headers["X-API-Key"] = self.key
        self.assertEqual(
            self.client.get(self.url, headers=headers).status_code, 403
        )

    def test_disabled_local_mode(self):
        front = WorkspaceFront(
            self.secured, ROOT / "workspace_ui"
        )
        with TestClient(
            front,
            base_url="http://127.0.0.1:8000",
            client=("127.0.0.1", 50000)
        ) as c:
            self.assertEqual(
                c.get(self.url, headers=self.headers).status_code, 403
            )

    def test_post_body_preserved(self):
        body = {"source": "Example", "target": "Beispiel"}
        r = self.client.post(
            "/workspace/local/v1/analyze",
            headers=self.headers,
            json=body
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), body)

    def test_key_not_exposed(self):
        for path in ("/", "/workspace/app.js"):
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200)
            self.assertNotIn(self.key, r.text)

    def test_duplicate_local_header(self):
        headers = list(self.headers.items())
        headers.append(("X-Ernesto-Local", "1"))
        self.assertEqual(
            self.client.get(self.url, headers=headers).status_code, 403
        )


if __name__ == "__main__":
    unittest.main()
