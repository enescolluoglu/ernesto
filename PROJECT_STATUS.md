# ERNESTO — Project status

Current candidate: **v0.9.7-dev**. Public release not yet approved.

## Verified checkpoints

- MacBook Air M2 / Python 3.14.11: 509 local tests passed in standard and optimized mode after Stage 7.
- Public snapshot: 470 tests in standard and optimized mode; clean macOS install from 56 hashed cached wheels passed.
- Linux dependency installation with Python 3.14.11 and CPU-only PyTorch 2.16.0 verified; GitHub-hosted runner not yet executed.
- Pre-Stage-7 Ruff targeted checks passed, Bandit 0 high / 0 medium / 12 low, pip-audit no known vulnerabilities at scan time, Gitleaks 0 findings across 147 candidate files.
- 50-segment development regression: 50 classified according to provisional labels. External EN–DE research result F1 24.06%. Neither establishes generalized accuracy.

## Stage 7 changes

Updated README, architecture, methodology, limitations, reference bibliography, API and contributor guides. Refreshed local workspace design, official orange palette and original cat/checkmark mark. Added two brand asset security tests. See the [Stage 7 validation note](docs/STAGE7_VALIDATION.md) for the 472 public Linux tests and real-model checks.

## Remaining release work

- Stage 7 Mac verification passed, including desktop Safari. Final public-candidate manifest and exact publication scan are separate from the private working copy.
- Review dataset/sample provenance and redistribution, scan exact final files, establish private security reporting route.
- Initialize Git and publish only with explicit user approval; check hosted CI and correct failures before claiming it passes.
- Create demo and portfolio materials; distinguish AI-assisted development and independently understood technical work.
- Independent linguistic validation, broader natural data, and production hardening remain future development.
