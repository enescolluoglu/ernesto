"""ERNESTO 0.8.5-dev local gateway. Run from project root with one worker.
python ernesto_secure.py check
python ernesto_secure.py serve
"""
import os
import secrets
import time
from collections import deque
from pathlib import Path
from threading import Lock

from starlette.responses import JSONResponse
from starlette.datastructures import MutableHeaders

LIMIT = 4 * 1024 * 1024
PUBLIC = {"/docs", "/openapi.json", "/health"}


class LocalGateway:
    def __init__(self, app, key, *, limit=LIMIT, requests=60, clock=time.monotonic):
        if (
            not isinstance(key, str)
            or len(key) != 64
            or any(c not in "0123456789abcdefABCDEF" for c in key)
        ):
            raise ValueError("Set ERNESTO_API_KEY to a random 64-character hex token.")
        self.key = key.encode("ascii")
        self.app = app
        self.limit = limit
        self.requests = requests
        self.clock = clock
        self.window = deque()
        self.lock = Lock()

    def retry(self):
        with self.lock:
            now = self.clock()
            while self.window and self.window[0] <= now - 60:
                self.window.popleft()
            if len(self.window) >= self.requests:
                return max(1, int(self.window[0] + 60 - now) + 1)
            self.window.append(now)
            return 0

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            if scope["type"] == "websocket":
                return await send({"type": "websocket.close", "code": 1008})
            return await self.app(scope, receive, send)

        async def out(message):
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["Cache-Control"] = "no-store"
                headers["X-Content-Type-Options"] = "nosniff"
            await send(message)

        async def fail(code, detail, extra=None):
            await JSONResponse({"detail": detail}, status_code=code,
                               headers=extra)(scope, receive, out)

        def values(name):
            return [v for k, v in scope["headers"] if k.lower() == name]

        if scope["method"] != "GET" or scope["path"] not in PUBLIC:
            keys = values(b"x-api-key")
            if len(keys) != 1 or not secrets.compare_digest(keys[0], self.key):
                return await fail(401, "API key required", {"WWW-Authenticate": "APIKey"})
            wait = self.retry()
            if wait:
                return await fail(429, "Request limit reached", {"Retry-After": str(wait)})

        lengths = values(b"content-length")
        if lengths:
            if len(lengths) != 1 or not lengths[0].isdigit() or len(lengths[0]) > 18:
                return await fail(400, "Invalid content length")
            if int(lengths[0]) > self.limit:
                return await fail(413, "Request too large")

        body = bytearray()
        while True:
            chunk = await receive()
            if chunk["type"] == "http.disconnect":
                return
            part = chunk.get("body", b"")
            if len(body) + len(part) > self.limit:
                return await fail(413, "Request too large")
            body.extend(part)
            if not chunk.get("more_body", False):
                break
        sent = False

        async def replay():
            nonlocal sent
            if sent:
                return await receive()
            sent = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        cleaned = dict(scope, headers=[(k, v) for k, v in scope["headers"]
                                      if k.lower() != b"x-api-key"])
        await self.app(cleaned, replay, out)


def gateway(app, key, **kwargs):
    wrapper = LocalGateway(app, key, **kwargs)
    schema = app.openapi()
    schemes = schema.setdefault("components", {}).setdefault("securitySchemes", {})
    schemes["ErnestoKey"] = {"type": "apiKey", "in": "header", "name": "X-API-Key"}
    schema["info"]["version"] = "0.8.5-dev"
    for path, entry in schema["paths"].items():
        for method, operation in entry.items():
            if method in {"get","post","put","delete","patch","head","options","trace"}:
                if not (path in PUBLIC and method == "get"):
                    operation["security"] = [{"ErnestoKey": []}]
    app.openapi_schema = schema
    return wrapper


def check(app):
    from fastapi.testclient import TestClient
    key = secrets.token_hex(32)
    auth = {"X-API-Key": key}
    now = [0.0]
    secured = gateway(app, key, limit=128, requests=4, clock=lambda: now[0])
    with TestClient(secured) as c:
        if not (c.get('/health').status_code == 200):
            raise AssertionError('Validation failed: ernesto_secure.py:123')
        if not (c.get('/docs').status_code == 200):
            raise AssertionError('Validation failed: ernesto_secure.py:124')
        schema = c.get("/openapi.json").json()
        if not (schema['paths']['/v1/reviews']['post']['security'] == [{'ErnestoKey': []}]):
            raise AssertionError('Validation failed: ernesto_secure.py:126')
        for endpoint in ("analyze", "analyze/batch", "repair", "reviews"):
            if not (c.post('/v1/' + endpoint, json={}).status_code == 401):
                raise AssertionError('Validation failed: ernesto_secure.py:128')
        path = "/v1/capabilities"
        if not (c.get(path, headers={'X-API-Key': 'wrong'}).status_code == 401):
            raise AssertionError('Validation failed: ernesto_secure.py:130')
        if not (c.get(path, headers=[('X-API-Key', key)] * 2).status_code == 401):
            raise AssertionError('Validation failed: ernesto_secure.py:131')
        r = c.get(path, headers=auth)
        if not (r.status_code == 200 and r.headers['cache-control'] == 'no-store'):
            raise AssertionError('Validation failed: ernesto_secure.py:133')
        if not (c.post('/v1/analyze', headers=auth, json={}).status_code == 422):
            raise AssertionError('Validation failed: ernesto_secure.py:134')
        if not (c.post('/v1/analyze', headers=auth, content=b'x' * 129).status_code == 413):
            raise AssertionError('Validation failed: ernesto_secure.py:135')
        if not (c.post('/v1/analyze', headers=auth, content=iter([b'x' * 70] * 2)).status_code == 413):
            raise AssertionError('Validation failed: ernesto_secure.py:136')
        r = c.get(path, headers=auth)
        if not (r.status_code == 429 and int(r.headers['retry-after']) > 0):
            raise AssertionError('Validation failed: ernesto_secure.py:138')
        now[0] = 61
        if not (c.get(path, headers=auth).status_code == 200):
            raise AssertionError('Validation failed: ernesto_secure.py:140')
    print("GATEWAY OK | Swagger | 401 | 200 | 422 | 413 | 429 | reset")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["check","serve"])
    args = parser.parse_args()
    os.chdir(Path(__file__).resolve().parent)
    from ernesto_api import app
    if args.action == "check":
        if not __debug__:
            raise SystemExit("Run without Python optimization.")
        check(app)
    else:
        import uvicorn
        secured = gateway(app, os.environ.get("ERNESTO_API_KEY"))
        uvicorn.run(secured, host="127.0.0.1", port=8000, workers=1,
                    proxy_headers=False, access_log=False)
