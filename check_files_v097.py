"""Real model, secured API and file-review workflow smoke test."""
import hashlib
import json
import secrets
from datetime import datetime,timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fastapi.testclient import TestClient
from ernesto_v09_server import build

ROOT=Path(__file__).resolve().parent

def run():
    if not __debug__:
        raise SystemExit("Run without -O.")
    files={
        "csv":"samples/csv/ernesto_demo.csv",
        "xliff12":"samples/xliff/ernesto_demo.xlf",
        "xliff20":"samples/xliff/ernesto_demo20.xlf",
        "tmx":"samples/tmx/ernesto_demo.tmx",
        "json":"samples/json/tr.json",
        "po":"samples/po/ernesto_demo.po"
    }
    paths={k:ROOT/v for k,v in files.items()}
    paths["source"]=ROOT/"samples/json/en.json"
    paths["glossary"]=ROOT/"samples/tbx/ernesto_demo.tbx"
    before={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in paths.items()}
    key=secrets.token_hex(32)
    auth={"X-API-Key":key}
    outputs={}
    with TemporaryDirectory() as tmp,patch("ernesto_api_review.ROOT",Path(tmp)), TestClient(build(key)) as c:
        if not (c.get('/v1/capabilities').status_code == 401):
            raise AssertionError('Validation failed: check_files_v097.py:33')
        if not (c.post('/v1/files/analyze').status_code == 401):
            raise AssertionError('Validation failed: check_files_v097.py:34')
        if not (c.get('/v1/capabilities', headers=auth).status_code == 200):
            raise AssertionError('Validation failed: check_files_v097.py:35')
        schema=c.get("/openapi.json").json()
        if not (schema['paths']['/v1/files/analyze']['post']['security'] == [{'ErnestoKey': []}]):
            raise AssertionError('Validation failed: check_files_v097.py:37')
        for kind in files:
            uploads={"file":(paths[kind].name,paths[kind].read_bytes())}
            fields={"format":kind}
            if kind in ("json","po"):
                fields["language"]="tr"
            if kind=="json":
                uploads["source_file"]=(paths["source"].name,paths["source"].read_bytes())
                uploads["glossary"]=(paths["glossary"].name,paths["glossary"].read_bytes())
                fields["create_review"]="true"
            response=c.post("/v1/files/analyze",headers=auth,files=uploads,data=fields)
            response.raise_for_status()
            r=response.json()
            print(kind, r["records"],r["counts"],flush=True)
            if not (r['confirmed_errors'] is None):
                raise AssertionError('Validation failed: check_files_v097.py:51')
            if not (r['counts'].get('missing_target') == 1):
                raise AssertionError('Validation failed: check_files_v097.py:52')
            outputs[kind]=r
        for kind in ("xliff12","xliff20"):
            if not (outputs[kind]['counts'].get('locked') == 1):
                raise AssertionError('Validation failed: check_files_v097.py:55')
        if not (len(outputs['tmx']['consistency_candidates']) == 1):
            raise AssertionError('Validation failed: check_files_v097.py:56')
        if not (outputs['tmx']['duplicate_groups'] == 1):
            raise AssertionError('Validation failed: check_files_v097.py:57')
        if not (outputs['po']['counts'].get('unsupported_plural') == 1):
            raise AssertionError('Validation failed: check_files_v097.py:58')
        if not (outputs['po']['counts'].get('fuzzy_review') == 1):
            raise AssertionError('Validation failed: check_files_v097.py:59')
        r=outputs["json"]
        if not (r['counts'].get('extra_target') == 1):
            raise AssertionError('Validation failed: check_files_v097.py:61')
        if not (any((i['detector'] == 'tbx_terminology' for row in r['results'] for i in row['issues']))):
            raise AssertionError('Validation failed: check_files_v097.py:62')
        if not (any((i['detector'] == 'structural_rule' for row in r['results'] for i in row['issues']))):
            raise AssertionError('Validation failed: check_files_v097.py:63')
        url="/v1/reviews/"+r["review"]["review_id"]
        response=c.get(url,headers=auth)
        response.raise_for_status()
        review=response.json()
        fid=next(k for k,v in review["findings"].items() if v["detector"]=="tbx_terminology")
        decision=dict(finding_id=fid,reviewer="integration-test",
                      decision="deferred",reason="Synthetic test",expected_revision=0)
        res=c.post(url+"/decisions",headers=auth,json=decision)
        res.raise_for_status()
        if not (c.post(url + '/decisions', headers=auth, json=decision).status_code == 409):
            raise AssertionError('Validation failed: check_files_v097.py:73')
        if not (c.get(url + '/summary', headers=auth).json()['deferred'] == 1):
            raise AssertionError('Validation failed: check_files_v097.py:74')
        if not (len(c.get(url + '/history', headers=auth).json()) == 1):
            raise AssertionError('Validation failed: check_files_v097.py:75')
        # Test session was ephemeral; omit its unusable review identifier.
        r.pop("review",None)
    if not (before == {k: hashlib.sha256(p.read_bytes()).hexdigest() for k, p in paths.items()}):
        raise AssertionError('Validation failed: check_files_v097.py:78')
    out=ROOT/"research/technical"
    out.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    result=out/f"file_integration_{stamp}.json"
    result.write_text(json.dumps(dict(version="0.9.7-dev",
        synthetic_demo=True,independent_evaluation=False,
        sample_hashes=before,formats=outputs,review_check="passed",
        authentication_check="passed",source_integrity="passed",
        review_test_storage="temporary"),ensure_ascii=False,indent=2),encoding="utf8")
    print("FILE INTEGRATION OK | 6 formats | TBX | review | 401 | 409 | intact inputs")
    print("Report:",result)


if __name__=="__main__":
    run()
