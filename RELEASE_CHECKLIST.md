# Release candidate checklist

Status: **Owner-approved public source candidate; final visibility and tagged release to be completed**. Version: v0.9.7-dev.

## Evidence

- [Project status](PROJECT_STATUS.md) and [Stage 7 verification](docs/STAGE7_VALIDATION.md).
- [Security](SECURITY.md) and [Evaluation](docs/EVALUATION.md).
- The public-candidate manifest hashes each selected file except itself; it is an integrity inventory, not a digital signature. Verify the exact candidate, including the manifest, using the external final scan before staging it.

## Before publication

- [x] Owner confirmed authorization to publish source, AI-assisted original brand mark, demonstration fixtures, documentation and aggregate results on 1 January 2027. Held-back datasets remain excluded.
- [x] Verify that private corpus files, raw external data, review sessions, credentials, caches, weights, generated audit logs and virtual environments are absent. Dataset hashes and provenance notes are metadata only.
- [ ] Verify the exact file manifest and run secret detection and the public suite on this clean candidate. Repeat verification after edits.
- [ ] Enable GitHub private vulnerability reporting immediately when the repository becomes public (the feature is for public repositories).
- [x] Initial private GitHub push and hosted CI passed (commit `fd8cf14`). Owner approved public visibility on 1 January 2027.
- [ ] Verify the final local-access update CI, then change visibility and create the v0.9.7-dev pre-release.
- [ ] Check the actual Git index against the reviewed inventory before commit/push. Do not use the private working directory for publication.

## Known limits

The four held-back historical fixtures remain excluded pending redistribution review, as do external raw MQM inputs. Sample files are small purpose-built demonstrations; independent annotation and broader data provenance review remain incomplete. The project is a local research prototype, not a hosted production service. The initial hosted GitHub CI passed on commit `fd8cf14`; later changes require a fresh run. No perfect-accuracy or vulnerability-free claim is made.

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
