"""Security regression tests for ERNESTO's local gateway."""

import secrets
import unittest
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from ernesto_secure import LocalGateway
from ernesto_workspace import WorkspaceFront


class GatewaySecurityTests(unittest.TestCase):

    def setUp(self):
        self.key = secrets.token_hex(32)
        self.auth = {"X-API-Key": self.key}
        self.now = [0.0]

        app = FastAPI()

        @app.get("/health")
        def health():
            return {"status": "ok"}

        @app.get("/v1/protected")
        def protected(request: Request):
            return {
                "ok": True,
                "key_visible": "x-api-key" in request.headers
            }

        @app.post("/v1/protected")
        async def receive_body(request: Request):
            return {"size": len(await request.body())}

        self.gateway = LocalGateway(
            app,
            self.key,
            limit=128,
            requests=4,
            clock=lambda: self.now[0]
        )

        self.client = TestClient(self.gateway)
        self.addCleanup(self.client.close)

    def test_public_health(self):
        self.assertEqual(
            self.client.get("/health").status_code, 200
        )

    def test_missing_api_key(self):
        self.assertEqual(
            self.client.get("/v1/protected").status_code, 401
        )

    def test_wrong_api_key(self):
        response = self.client.get(
            "/v1/protected",
            headers={"X-API-Key": "incorrect"}
        )
        self.assertEqual(response.status_code, 401)

    def test_duplicate_api_key(self):
        response = self.client.get(
            "/v1/protected",
            headers=[("X-API-Key", self.key)] * 2
        )
        self.assertEqual(response.status_code, 401)

    def test_valid_api_key(self):
        response = self.client.get(
            "/v1/protected", headers=self.auth
        )
        self.assertEqual(response.status_code, 200)

    def test_api_key_stripped(self):
        response = self.client.get(
            "/v1/protected", headers=self.auth
        )
        self.assertFalse(response.json()["key_visible"])

    def test_security_headers(self):
        response = self.client.get(
            "/v1/protected", headers=self.auth
        )
        self.assertEqual(
            response.headers["cache-control"], "no-store"
        )
        self.assertEqual(
            response.headers["x-content-type-options"],
            "nosniff"
        )

    def test_unauthorized_security_headers(self):
        response = self.client.get("/v1/protected")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(
            response.headers["cache-control"], "no-store"
        )

    def test_request_size_limit(self):
        response = self.client.post(
            "/v1/protected",
            headers=self.auth,
            content=b"x" * 129
        )
        self.assertEqual(response.status_code, 413)

    def test_request_size_boundary(self):
        response = self.client.post(
            "/v1/protected",
            headers=self.auth,
            content=b"x" * 128
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["size"], 128)

    def test_streaming_size_limit(self):
        response = self.client.post(
            "/v1/protected",
            headers=self.auth,
            content=iter([b"x" * 70, b"x" * 70])
        )
        self.assertEqual(response.status_code, 413)

    def test_rate_limit_and_reset(self):
        for _ in range(4):
            response = self.client.get(
                "/v1/protected", headers=self.auth
            )
            self.assertEqual(response.status_code, 200)

        response = self.client.get(
            "/v1/protected", headers=self.auth
        )
        self.assertEqual(response.status_code, 429)
        self.assertGreater(
            int(response.headers["retry-after"]), 0
        )

        self.now[0] = 61.0

        response = self.client.get(
            "/v1/protected", headers=self.auth
        )
        self.assertEqual(response.status_code, 200)

    def test_invalid_host(self):
        front = WorkspaceFront(
            self.gateway, Path("workspace_ui")
        )
        with TestClient(front) as client:
            response = client.get(
                "/", headers={"Host": "example.invalid"}
            )
            self.assertEqual(response.status_code, 400)

    def test_cross_origin_rejected(self):
        front = WorkspaceFront(
            self.gateway, Path("workspace_ui")
        )
        with TestClient(
            front, base_url="http://127.0.0.1:8000"
        ) as client:
            response = client.get(
                "/",
                headers={"Origin": "https://example.invalid"}
            )
            self.assertEqual(response.status_code, 403)

    def test_same_origin_allowed(self):
        front = WorkspaceFront(
            self.gateway, Path("workspace_ui")
        )
        with TestClient(
            front, base_url="http://127.0.0.1:8000"
        ) as client:
            response = client.get(
                "/",
                headers={"Origin": "http://127.0.0.1:8000"}
            )
            self.assertEqual(response.status_code, 200)

    def test_workspace_security_headers(self):
        front = WorkspaceFront(
            self.gateway, Path("workspace_ui")
        )
        with TestClient(
            front, base_url="http://127.0.0.1:8000"
        ) as client:
            response = client.get("/")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(
                response.headers["x-frame-options"], "DENY"
            )
            self.assertEqual(
                response.headers["referrer-policy"],
                "no-referrer"
            )
            self.assertIn(
                "frame-ancestors 'none'",
                response.headers["content-security-policy"]
            )
            self.assertNotIn(self.key, response.text)

    def test_workspace_post_rejected(self):
        front = WorkspaceFront(
            self.gateway, Path("workspace_ui")
        )
        with TestClient(
            front, base_url="http://127.0.0.1:8000"
        ) as client:
            self.assertEqual(
                client.post("/").status_code, 405
            )


if __name__ == "__main__":
    unittest.main()
