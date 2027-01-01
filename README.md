<p align="center"><img src="workspace_ui/ernesto-mark.png" width="110" alt="ERNESTO cat and checkmark logo"></p>

# ERNESTO

**Explainable multilingual localization quality assurance and human-controlled repair.**

Research prototype · v0.9.7-dev · Python 3.14.11 · MIT

[![ERNESTO checks](https://github.com/enescolluoglu/ernesto/actions/workflows/ci.yml/badge.svg)](https://github.com/enescolluoglu/ernesto/actions/workflows/ci.yml)
[![Secret scan](https://github.com/enescolluoglu/ernesto/actions/workflows/secrets.yml/badge.svg)](https://github.com/enescolluoglu/ernesto/actions/workflows/secrets.yml)

ERNESTO helps linguists and localization engineers find potentially costly translation issues before delivery. It combines explicit language rules, structural and terminology checks, polarity heuristics and multilingual sentence embeddings. Findings include evidence; reviewers retain the final decision. Original translation inputs are preserved.

## What it supports

- English to Turkish, German, French, Spanish and Italian.
- Segment and batch QA; controlled repair proposals for selected patterns.
- Read-only auditing of CSV, XLIFF 1.2/2.0, TMX 1.4, paired JSON and UTF-8 Gettext PO, with optional TBX termbases.
- Local browser workspace, authenticated REST API, JSON reports, persistent review sessions and audit history.
- A pinned multilingual MiniLM model running on CPU, without a paid inference API.

Detection and repair coverage varies by language and category. File readers support documented subsets. No automatic correction, full MQM certification, production hosting or independent validation is claimed.

## Quick start

Install standard CPython **3.14.11**. From the project directory, create a virtual environment:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
```

Apple Silicon (macOS 15):

```bash
python -m pip install --require-hashes --only-binary=:all: -r requirements-macos-arm64.txt
```

Ubuntu 24.04 x86_64 (CPU):

```bash
python -m pip install --require-hashes --only-binary=:all: -r requirements-ci-linux.txt
```

The Linux lock uses the official CPU build of PyTorch 2.16.0. Other platforms are not verified; the base `requirements-lock.txt` is an environment inventory, not a universal hash lock.

Prepare the semantic model cache once with an internet connection. Verify the snapshot against `research/model_manifest.json`. Model weights are not included.

```bash
HF_HUB_OFFLINE=0 python -c 'from huggingface_hub import snapshot_download; from ernesto_neural import MODEL_NAME, MODEL_REVISION; snapshot_download(MODEL_NAME, revision=MODEL_REVISION, allow_patterns=["*.json", "1_Pooling/config.json", "model.safetensors", "README.md"])'
python -m pip check
```

Start the local workspace:

```bash
python ernesto_workspace.py serve
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/).
The browser connects automatically. No API key entry,
external inference API or paid subscription is required.
The pinned semantic model must already be cached.

For optional authenticated REST API integration, generate
a key before starting the server:

```bash
export ERNESTO_API_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python ernesto_workspace.py serve
```

Direct protected API requests require the X-API-Key header.
The browser workspace remains available through its restricted
same-origin local access mechanism. Never share credentials.

Run only on a trusted local computer. The launcher binds to
loopback, uses one worker and loads the model offline.
Stop with Ctrl+C. Remote and multi-user deployment are unsupported.

Load the built-in example and run a quality check, or upload a file from `samples/`. For API usage, see [the API guide](docs/API.md).

## Architecture

```mermaid
flowchart LR
    A[Segment / file] --> B[Local gateway]
    B --> C[Hybrid pipeline]
    C --> D[Candidate findings]
    D --> E[Human review]
    D --> F[Selective repair proposal]
    F --> E
    E --> G[Local audit history]
```

See [Architecture](ARCHITECTURE.md) for engine boundaries, data flows and safeguards.

## Research results

Archived segment-level binary classification experiments, in percent:

| Evaluation cohort | n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| Synthetic challenge, original calibrated | 300 | 72.91 | 98.67 | 83.85 |
| WMT2020 EN–DE, original calibrated | 200 | 48.48 | 16.00 | 24.06 |
| Fresh synthetic probe, original fixed | 100 | 69.23 | 72.00 | 70.59 |
| Fresh synthetic probe, prior calibrated | 100 | 66.67 | 84.00 | 74.34 |

A separate 50-segment development regression recorded TP=30, TN=20, FP=0, FN=0. It is a regression fixture; it must not be interpreted as general translation accuracy. The WMT result demonstrates a substantial generalization gap. Synthetic labels are provisional; calibration is research-only, and production-in-prototype inference retains the original 0.65 threshold. The current default model revision is pinned, but previous experiment revisions are not fully verified.

See [evaluation methodology](docs/EVALUATION.md), [research references](docs/RESEARCH_REFERENCES.md), [limitations](docs/LIMITATIONS.md) and [aggregate data](research/public_aggregates.json).

## Testing and quality

```bash
HF_HUB_OFFLINE=1 python tools/ci_tests.py
HF_HUB_OFFLINE=1 python -O tools/ci_tests.py
HF_HUB_OFFLINE=1 python ernesto_workspace.py check
HF_HUB_OFFLINE=1 python check_files_v097.py
```

The public suite passed 470 tests on a clean macOS environment before Stage 7. The updated public suite passed 472 tests in both normal and optimized mode on Linux, and the real-model workspace and six-format integrations passed. The full local suite passed 509 tests in both modes on macOS after Stage 7 and additionally requires the held-back fixtures (37 tests). Desktop Safari smoke checks passed; mobile and Chromium remain unverified. Do not expect a public checkout to run these four historical modules. Real-model workspace/file checks require the pinned model cache. CI workflows include public tests, Ruff, Bandit, dependency auditing and Gitleaks; the first GitHub-hosted run on commit `fd8cf14` passed the offline tests, quality and secret-scan jobs on 1 January 2027. See [Project status](PROJECT_STATUS.md) and [Stage 7 verification](docs/STAGE7_VALIDATION.md).

## Repository guide

| Path | Purpose |
|---|---|
| `ernesto_hybrid.py`, `ernesto_pipeline.py` | Orchestration and deterministic QA |
| `ernesto_neural.py`, `ernesto_polarity.py` | Semantic and polarity signals |
| `ernesto_hybrid_repair.py` | Conservative proposal validation |
| `ernesto_files.py`, format modules | Localization file adapters |
| `ernesto_api*.py`, `ernesto_workspace.py` | Local API and browser workspace |
| `ernesto_review.py`, `ernesto_storage.py` | Human decisions and persistence |
| `config/`, `samples/` | Configuration and demonstration inputs |
| `research/` | Public aggregates and provenance metadata |
| `tools/`, `.github/workflows/` | Quality gates and CI |

[Workspace guide](docs/WORKSPACE_UI.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Roadmap](ROADMAP.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)

## License and attribution

MIT © 2026 Enes Çöllüoğlu. Third-party dependencies and the external semantic model retain their respective licenses. Private corpora, raw WMT inputs, historical annotation queues, local reviews and model weights are excluded. The project is independent and is not endorsed by any referenced researchers or organizations.

Developed as a language and localization engineering portfolio research project by **Enes Çöllüoğlu**, English Translation and Interpreting student, with AI-assisted development, testing and documentation.

## Final release verification

- Full local test suite: 524/524 passed.
- Full optimized local suite: 524/524 passed.
- Public reproducible suite: 487/487 passed.
- Public optimized suite: 487/487 passed.
- Test modules: 44 total, 40 public.
- File integration: six supported formats verified.
- Ruff: configured checks passed.
- Bandit: 12 low, zero medium or high findings.
- Dependency audit: 56 packages, no known vulnerabilities.
- Hosted CI and secret scan: passed on commit 0783fc8.
- Owner publication approval: 1 January 2027.
- Final documentation commit requires fresh hosted CI.

The 37 local-only tests require held-back research fixtures.
Those fixtures are excluded from public distribution.
Passing tests does not establish perfect translation accuracy
or absence of security vulnerabilities.

ERNESTO is an MIT-licensed research pre-release.
Independent penetration testing has not been performed.
