"""Local ERNESTO workspace; API routes retain the v0.9 security gateway."""
import argparse
import secrets
import re
import json
import os
from pathlib import Path
from starlette.responses import Response, JSONResponse

ROOT=Path(__file__).resolve().parent
ASSETS={"/":("index.html","text/html"),"/workspace/style.css":("style.css","text/css"),
        "/workspace/app.js":("app.js","application/javascript"),
        "/workspace/ernesto-mark.png":("ernesto-mark.png","image/png")}
CSP="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
HEADERS={"Content-Security-Policy":CSP,"Cache-Control":"no-store","X-Content-Type-Options":"nosniff",
         "Referrer-Policy":"no-referrer","X-Frame-Options":"DENY"}
HOSTS=("127.0.0.1:8000","localhost:8000","127.0.0.1","localhost")

class WorkspaceFront:
    """Public UI shell only. All other paths go through existing gateway."""
    def __init__(self,secured,assets,allowed_hosts=HOSTS,local_key=None):
        self.local_key=local_key
        self.secured=secured
        self.allowed_hosts=set(allowed_hosts)
        self.assets={}
        for path,(name,mime) in ASSETS.items():
            self.assets[path]=((Path(assets)/name).read_bytes(),mime)

    async def __call__(self,scope,receive,send):
        if scope["type"]!="http":
            return await self.secured(scope,receive,send)
        hosts=[v.decode("ascii",errors="replace").lower() for k,v in scope["headers"] if k.lower()==b"host"]
        if len(hosts)!=1 or hosts[0] not in self.allowed_hosts:
            return await JSONResponse({"detail":"Local host required"},status_code=400,headers=HEADERS)(scope,receive,send)
        origins=[v.decode("ascii",errors="replace") for k,v in scope["headers"] if k.lower()==b"origin"]
        if origins and (len(origins)!=1 or origins[0]!="http://"+hosts[0]):
            return await JSONResponse({"detail":"Same-origin requests only"},status_code=403,headers=HEADERS)(scope,receive,send)
        if scope["path"].startswith("/workspace/local/"):
            headers=scope["headers"]
            def values(name):
                return [v for k,v in headers if k.lower()==name]

            client=scope.get("client")
            if (
                not self.local_key
                or not client
                or client[0] not in ("127.0.0.1","::1")
                or values(b"sec-fetch-site") != [b"same-origin"]
                or values(b"x-ernesto-local") != [b"1"]
                or values(b"x-api-key")
            ):
                return await JSONResponse(
                    {"detail":"Local workspace access denied"},
                    status_code=403,headers=HEADERS
                )(scope,receive,send)

            path=scope["path"].removeprefix("/workspace/local")
            method=scope["method"]
            allowed={
                "/v1/capabilities":"GET",
                "/v1/workspace/research":"GET",
                "/v1/analyze":"POST",
                "/v1/repair":"POST",
                "/v1/files/analyze":"POST",
                "/v1/reviews":"POST",
            }
            review_match=(
                method=="GET" and re.fullmatch(
                    r"/v1/reviews/[0-9a-fA-F-]{36}",path
                )
            ) or (
                method=="POST" and re.fullmatch(
                    r"/v1/reviews/[0-9a-fA-F-]{36}/decisions",path
                )
            )
            if allowed.get(path)!=method and not review_match:
                return await JSONResponse(
                    {"detail":"Unsupported workspace route"},
                    status_code=404,headers=HEADERS
                )(scope,receive,send)

            local_scope=dict(scope)
            local_scope["path"]=path
            local_scope["raw_path"]=path.encode("ascii")
            local_scope["headers"]=[
                (k,v) for k,v in headers
                if k.lower()!=b"x-ernesto-local"
            ]+[(b"x-api-key",self.local_key.encode("ascii"))]
            return await self.secured(local_scope,receive,send)

        if scope["path"] in self.assets:
            if scope["method"] not in ("GET","HEAD"):
                return await Response(status_code=405,headers={**HEADERS,"Allow":"GET, HEAD"})(scope,receive,send)
            data,mime=self.assets[scope["path"]]
            return await Response(content=data if scope["method"]=="GET" else b"",media_type=mime,headers=HEADERS)(scope,receive,send)
        return await self.secured(scope,receive,send)

def read_public_aggregate(root):
    """Read only validated, publication-safe research metrics."""
    import math

    expected = {
        "Synthetic challenge · original calibrated": 300,
        "WMT2020 EN–DE · original calibrated": 200,
        "Fresh synthetic probe · original fixed": 100,
        "Fresh synthetic probe · prior calibrated": 100,
    }

    path = Path(root) / "research" / "public_aggregates.json"

    try:
        with path.open("rb") as file:
            raw = file.read(65537)

        if len(raw) > 65536:
            return []

        data = json.loads(raw)

        if type(data["schema_version"]) is not int:
            return []

        if data["schema_version"] != 1:
            return []

        if data["prototype"] is not True:
            return []

        if data["independent_synthetic_validation"] is not False:
            return []

        rows = data["results"]

        if not isinstance(rows, list) or len(rows) != len(expected):
            return []

        result = []
        seen = set()

        for row in rows:
            if not isinstance(row, dict):
                return []

            if set(row) != {"cohort", "n", "precision", "recall", "f1"}:
                return []

            label = row["cohort"]

            if not isinstance(label, str):
                return []

            if label not in expected or label in seen:
                return []

            if type(row["n"]) is not int or row["n"] != expected[label]:
                return []

            for name in ("precision", "recall", "f1"):
                value = row[name]

                if type(value) not in (int, float):
                    return []

                if not 0 <= value <= 1 or not math.isfinite(value):
                    return []

            seen.add(label)
            result.append(dict(row))

        return result

    except (OSError, ValueError, KeyError, TypeError, OverflowError):
        return []


def read_aggregate(root):
    """Extract only aggregate metrics. Never serve corpus, reviews or paths."""
    directory=Path(root)/"research"/"academic_v10"
    rows=[]
    def append(label,metric):
        if not isinstance(metric,dict):return
        selected={k:metric.get(k) for k in ("n","precision","recall","f1")}
        if type(selected["n"]) is not int or any(type(v) not in (int,float) and v is not None for v in selected.values()):return
        rows.append(dict(cohort=label,**selected))
    for p in reversed(sorted(directory.glob("*/summary.json"))):
        try:
            data=json.loads(p.read_text(encoding="utf8"))
            if data["external"]["status"]!="completed":continue
            append("Synthetic challenge · original calibrated",data["challenge"]["overall"]["hybrid_calibrated"])
            append("WMT2020 EN–DE · original calibrated",data["external"]["summary"]["overall"]["hybrid_calibrated"])
            break
        except (OSError,ValueError,KeyError,TypeError):continue
    for p in reversed(sorted(directory.glob("checkpoint_*/CHECKPOINT_SUMMARY.json"))):
        try:
            data=json.loads(p.read_text(encoding="utf8"))
            append("Fresh synthetic probe · original fixed",data["new_probe_original"]["overall"]["hybrid_fixed"])
            append("Fresh synthetic probe · prior calibrated",data["new_probe_original"]["overall"]["hybrid_calibrated"])
            break
        except (OSError,ValueError,KeyError,TypeError):continue
    if not rows:
        rows = read_public_aggregate(root)
    return {"results":rows,"independent_synthetic_validation":False,"prototype":True}

def build_workspace(key, *, local_mode=False, **kwargs):
    from ernesto_api import app
    from ernesto_v09_server import build
    if not getattr(app.state,"workspace_installed",False):
        def research():
            return read_aggregate(ROOT)
        app.add_api_route("/v1/workspace/research",research,methods=["GET"],tags=["Workspace"])
        app.state.workspace_installed=True
    app.openapi_schema=None
    secured=build(key,**kwargs)
    return WorkspaceFront(secured,ROOT/"workspace_ui",local_key=key if local_mode else None)

def check():
    import secrets
    from unittest.mock import patch
    from tempfile import TemporaryDirectory
    from fastapi.testclient import TestClient
    secret=secrets.token_hex(32)
    auth={"X-API-Key":secret}
    segment={"segment_id":"UI-CHECK","source":"Welcome, {username}!","target":"Hoş geldiniz!","language":"tr"}
    with TemporaryDirectory() as tmp,patch("ernesto_api_review.ROOT",Path(tmp)):
        with TestClient(build_workspace(secret),base_url="http://127.0.0.1:8000") as c:
            p=c.get("/")
            if not (p.status_code == 200 and secret not in p.text and ("frame-ancestors 'none'" in p.headers['content-security-policy'])):
                raise AssertionError('Validation failed: ernesto_workspace.py:90')
            if not (c.get('/workspace/app.js').status_code == 200):
                raise AssertionError('Validation failed: ernesto_workspace.py:91')
            if not (c.get('/workspace/style.css').status_code == 200):
                raise AssertionError('Validation failed: ernesto_workspace.py:92')
            if not (c.get('/v1/capabilities').status_code == 401):
                raise AssertionError('Validation failed: ernesto_workspace.py:93')
            if not (c.get('/v1/workspace/research').status_code == 401):
                raise AssertionError('Validation failed: ernesto_workspace.py:94')
            if not (c.get('/v1/workspace/research', headers=auth).status_code == 200):
                raise AssertionError('Validation failed: ernesto_workspace.py:95')
            r=c.post("/v1/analyze",json=segment,headers=auth);r.raise_for_status()
            if not (r.json()['issue_candidates'] >= 1):
                raise AssertionError('Validation failed: ernesto_workspace.py:97')
            r=c.post("/v1/reviews",json={"segments":[segment]},headers=auth);r.raise_for_status()
            data=r.json();finding=next(iter(data["findings"]))
            url="/v1/reviews/"+data["review_id"]
            decision={"finding_id":finding,"expected_revision":data["revision"],"reviewer":"workspace-smoke-test","decision":"deferred","reason":"Synthetic integration test"}
            r=c.post(url+"/decisions",json=decision,headers=auth);r.raise_for_status()
            if not (c.get(url, headers=auth).json()['summary']['deferred'] == 1):
                raise AssertionError('Validation failed: ernesto_workspace.py:103')
            if not (c.get('/', headers={'Host': 'untrusted.example'}).status_code == 400):
                raise AssertionError('Validation failed: ernesto_workspace.py:104')
    print("WORKSPACE OK | UI assets | API authentication | live QA | review persistence | research aggregates | local host policy")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["serve","check"])
    args=p.parse_args()
    os.chdir(ROOT)
    os.environ["HF_HUB_OFFLINE"]="1"
    if args.action=="check":check();return
    key=os.environ.get("ERNESTO_API_KEY") or secrets.token_hex(32)
    import uvicorn
    uvicorn.run(build_workspace(key,local_mode=True),host="127.0.0.1",port=8000,workers=1,proxy_headers=False,access_log=False)

if __name__=="__main__":main()
