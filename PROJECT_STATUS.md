# ERNESTO — Project status

Current candidate: **v0.9.7-dev**. Owner approved public source publication on 1 January 2027. Repository visibility and the final tagged release are separate operations.

## Verified checkpoints

- MacBook Air M2 / Python 3.14.11: 509 local tests passed in standard and optimized mode after Stage 7.
- Public snapshot: 470 tests in standard and optimized mode; clean macOS install from 56 hashed cached wheels passed.
- Linux dependency installation with Python 3.14.11 and CPU-only PyTorch 2.16.0 verified; GitHub-hosted Ubuntu CI passed on initial commit `fd8cf14` on 1 January 2027: offline-tests (1m 44s), quality (27s), secret scan (10s).
- Pre-Stage-7 Ruff targeted checks passed, Bandit 0 high / 0 medium / 12 low, pip-audit no known vulnerabilities at scan time, Gitleaks 0 findings across 147 candidate files.
- 50-segment development regression: 50 classified according to provisional labels. External EN–DE research result F1 24.06%. Neither establishes generalized accuracy.

## Stage 7 changes

Updated README, architecture, methodology, limitations, reference bibliography, API and contributor guides. Refreshed local workspace design, official orange palette and original cat/checkmark mark. Added two brand asset security tests. See the [Stage 7 validation note](docs/STAGE7_VALIDATION.md) for the 472 public Linux tests and real-model checks.

## Remaining release work

- Stage 7 Mac verification passed, including desktop Safari. Final public-candidate manifest and exact publication scan are separate from the private working copy.
- Review dataset/sample provenance and redistribution, scan exact final files, establish private security reporting route.
- Initial private GitHub push and hosted CI succeeded. Owner approved publication; rerun CI on final documentation and manifest, change visibility and create a pre-release.
- Create demo and portfolio materials; distinguish AI-assisted development and independently understood technical work.
- Independent linguistic validation, broader natural data, and production hardening remain future development.

## Local workspace follow-up

The API-key-free browser workflow was manually exercised
on desktop Safari. Direct API authentication is retained.
The modified candidate requires fresh automated tests,
security scans, manifest verification and hosted CI before
public release.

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
