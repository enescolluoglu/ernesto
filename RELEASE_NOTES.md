# ERNESTO v0.9.7-dev — Initial public research pre-release

ERNESTO is an explainable multilingual localization quality assurance prototype. It combines deterministic language and structural rules, terminology validation, polarity heuristics and a pinned multilingual MiniLM model, with human-controlled review and selective repair.

## Highlights

- English to Turkish, German, French, Spanish and Italian.
- Segment and batch QA; CSV, XLIFF 1.2/2.0, TMX 1.4, paired JSON and UTF-8 Gettext PO audits, with optional TBX.
- Secure local API and browser workspace; review decisions, severity, evidence and audit history.
- Offline inference after the pinned model is cached.
- Platform-specific hashed dependency locks, automated tests and CI.
- MIT-licensed source and documentation; model weights, private corpora and review data are not included.

## Verification

- 509 local tests passed on macOS; 472 public tests passed in normal and optimized modes on macOS and Linux.
- Real-model workspace and six-format/TBX checks passed offline.
- First GitHub-hosted CI run (fd8cf14): offline-tests, quality and secret scan all passed.
- Final pre-approval package: 156 files; Gitleaks found zero potential secrets, Bandit reported zero medium/high findings and 12 low findings, and the locked base dependency audit found no known vulnerabilities at scan time.

## Research limitations

A 50-segment synthetic development regression had no misclassifications, but it does not establish generalized accuracy. Archived external WMT2020 EN–DE evaluation F1 was 24.06%; synthetic labels are provisional. The engine is a local research prototype, not a production-certified service. Independent linguistic validation, mobile/Chromium browser verification and independent penetration testing remain open.

See README.md for setup, docs/EVALUATION.md for methodology and SECURITY.md for disclosure guidance.

## Local workspace usability update

The browser workspace now connects automatically without
manual API credential entry. Direct authenticated API
integration remains supported. Desktop Safari checks covered
segment QA, CSV analysis, human review decisions, research
metrics, JSON export and a supported German repair proposal.
