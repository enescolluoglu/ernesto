"""Check real pipeline integration without creating permanent review records."""
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from ernesto_api import app

if __name__ == "__main__":
    with TemporaryDirectory() as tmp, patch("ernesto_api_review.ROOT", Path(tmp)), TestClient(app) as c:
        batch = {"segments":[dict(segment_id="FR-001", source="Welcome, {username}!",
                                  target="Bienvenue !", language="fr")]}
        r = c.post("/v1/reviews", json=batch)
        r.raise_for_status()
        data = r.json()
        url = "/v1/reviews/" + data["review_id"]
        fid = next(k for k,v in data["findings"].items()
                   if v["original_signal"] == "Placeholder mismatch")
        decision = dict(finding_id=fid, reviewer="integration-test",
                        expected_revision=0, decision="deferred",
                        reason="Temporary integration check")
        c.post(url+"/decisions",json=decision).raise_for_status()
        if not (c.post(url + '/decisions', json=decision).status_code == 409):
            raise AssertionError('Validation failed: check_review_v084.py:22')
        if not (c.get(url + '/summary').json()['deferred'] == 1):
            raise AssertionError('Validation failed: check_review_v084.py:23')
        if not (len(c.get(url + '/history').json()) == 1):
            raise AssertionError('Validation failed: check_review_v084.py:24')
        if not (c.get(url).json()['revision'] == 1):
            raise AssertionError('Validation failed: check_review_v084.py:25')
        print("REVIEW API OK | placeholder found | deferred: 1 | retry: 409 | history: 1")
