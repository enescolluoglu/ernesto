# Contributing to ERNESTO

Contributions should preserve reproducibility, translation integrity and human reviewer authority.

1. Read the [architecture](ARCHITECTURE.md) and [limitations](docs/LIMITATIONS.md).
2. Create a working branch locally. Install dependencies using the appropriate verified platform lock. Never add private translation data, credentials, weights or review sessions.
3. Keep changes focused. Provide small synthetic fixtures authored for testing and document their provenance. Include regression tests for new behavior and malformed inputs.
4. Run public tests in normal and optimized modes:

```bash
HF_HUB_OFFLINE=1 python tools/ci_tests.py
HF_HUB_OFFLINE=1 python -O tools/ci_tests.py
```

5. Install code-quality tools in a separate virtual environment from `tools/requirements-ci.txt` and run `python -I tools/ci_quality.py` from the project directory. The quality runner audits the pinned base package inventory; use the CI hash lock for Linux installation. Repeat Gitleaks on the intended publication files.
6. Describe the change, assumptions, test results, adverse cases and limitations. Changes to linguistic rules, thresholds or model revisions require new evidence and must distinguish calibration from held-out evaluation.

Keep original translation texts intact. Never convert an automatic flag into confirmed error without human review. Report potential security problems privately once a reporting channel is set up; see [SECURITY.md](SECURITY.md). PR review and hosted CI are planned; this candidate has not yet been published.
