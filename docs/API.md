# Local API guide

Start the secure workspace as described in the [README](../README.md). The OpenAPI schema is available at `http://127.0.0.1:8000/openapi.json`, with documentation at `/docs`. Use the secure launcher only. Pass the fresh local key via the `X-API-Key` header; do not embed it in examples, URLs or commits.

| Method | Route | Purpose |
|---|---|---|
| GET | /health | Health status, no key |
| GET | /v1/capabilities | Languages, domain, engines and limits |
| POST | /v1/analyze | One segment, evidence and candidates |
| POST | /v1/analyze/batch | Up to 100 unique segment IDs |
| POST | /v1/repair | Original plus controlled proposal |
| POST | /v1/files/analyze | Multipart file QA, optional review |
| POST | /v1/reviews | Create review from segments |
| GET | /v1/reviews/{review_id} | Session, revision, findings and history |
| GET | /v1/reviews/{review_id}/summary | Counts |
| GET | /v1/reviews/{review_id}/history | Decision audit |
| POST | /v1/reviews/{review_id}/decisions | Record human decision |
| GET | /v1/workspace/research | Aggregate-only results (workspace launcher) |

Example using an already connected secure launcher, with the environment key in memory:

```python
import os
import httpx

base = "http://127.0.0.1:8000"
headers = {"X-API-Key": os.environ["ERNESTO_API_KEY"]}
with httpx.Client(base_url=base, headers=headers, timeout=120, trust_env=False) as client:
    result = client.post("/v1/analyze", json={
        "segment_id": "example-001",
        "source": "Welcome, {username}!",
        "target": "Hoş geldiniz!",
        "language": "tr",
    })
    result.raise_for_status()
    print(result.json())
```

File analysis fields: `format` (csv, xliff12, xliff20, tmx, json, po), `file`, optional `source_file` (required for JSON), `language` (JSON and PO), optional `glossary` (TBX), and `create_review`. Inputs are never overwritten. Upload limits: 2 MiB per file, 3 MiB combined, 100 records. Example data are in `samples/`.

Decision payload: `finding_id`, `expected_revision`, `reviewer`, `decision` (confirmed/rejected/deferred), `severity` (minor/major/critical only for confirmed, else null), `reason`. Reload on HTTP 409, then reconfirm. Common errors: 401 invalid/missing credential, 413 size limit, 422 invalid input, 429 rate limit. A missing or unsupported target is an explicit status, not proof of quality.

Full request contracts live in the current OpenAPI schema and Python models. This local HTTP API is not intended for public deployment.

## Optional API integration

Set ERNESTO_API_KEY before launching the workspace if
programmatic authenticated access is required. The default
browser workflow does not require the user to enter a key.
The internal /workspace/local/ routes are browser-workspace
implementation details, not a public integration contract.
