# ERNESTO — Security Policy

## Project Scope

ERNESTO is a local-first localization engineering
research prototype, not a production-certified service.

## Security Architecture

- Loopback-only server binding.
- API key authentication.
- Constant-time credential comparison.
- Host and origin validation.
- Request size and rate limits.
- Secure XML parsing using defusedxml.
- DTD, entity and external reference restrictions.
- Restricted HTTPS research data downloads.
- Redirect rejection.
- Private review storage permissions.
- Atomic review publication.
- Human approval for translation repair.
- Remote model code execution disabled.
- Default semantic model revision pinned.

## Security Audit — 2026-12-31

### Static Analysis

Tool: Bandit 1.9.4

- Initial findings: 65
- Final findings: 10
- High severity: 0
- Medium severity: 0
- Low severity: 10
- Scan errors: 0

Remaining findings:

- B311: deterministic research sampling (2).
- B405: XML-related imports (8).

These findings were reviewed and retained without
suppressing the scanner rules.

### Dependency Vulnerability Audit

Tool: pip-audit 2.10.1

Result: No known vulnerabilities found at audit time.

Dependency consistency: pip check passed.

### Secret Detection

Tool: Gitleaks 8.30.1

- Scanned files: 141
- Findings: 0
- Exit code: 0

The scan covered selected release candidate files.
Final publication contents require separate verification.

### Regression Verification

- Automated tests: 507 passed.
- Multilingual regression: 50 segments.
- Misclassifications: 0 on this regression dataset.

## Stage 6 verification (pre-Stage-7)

Ruff selected checks passed on 97 Python files. Bandit found 12 low-severity
items (the previous 10 plus B404/B603 in the controlled QA tool runner), zero
medium/high findings and zero scan errors. pip-audit checked 56 pinned base
packages and reported no known vulnerabilities at that time. Gitleaks 8.30.1
reported zero findings on the 147-file pre-Stage-7 candidate. Final scans must
be repeated on the exact release contents.

## Stage 7 verification (1 January 2027)

- Mac full local suite: 509 passed in both standard and optimized mode.
- Linux public suite: 472 passed in both modes.
- Real-model workspace and file checks passed on both platforms.
- Stage 7 static analysis: 0 high, 0 medium, 12 low findings, 0 scan errors.
- Gitleaks: 0 findings on the 155-file Stage 7 public candidate.
- Desktop Safari manual interaction checks passed. This is not a penetration test.
- Final public-candidate file inventory and scan are distinct from the private working tree.

## Privacy

Private review sessions, credentials, model weights,
virtual environments, raw external evaluation data
and local audit outputs are excluded from publication.

## Known Limitations

- Security scans cannot prove absence of vulnerabilities.
- No independent penetration test has been performed.
- Runtime installation uses platform-specific hashed wheel locks for tested macOS/Linux targets. Other platforms and isolated QA-tool transitive hashes remain unverified.
- Historical model revisions are not fully verified.
- Local storage is not encrypted by ERNESTO.
- Public internet deployment is not supported.
- Regression results do not establish general accuracy.

## Reporting Security Issues

Do not publish credentials, private translation data
or sensitive exploit details in public issue reports.

Use the repository's [private security advisory form](https://github.com/enescolluoglu/ernesto/security/advisories/new) once private vulnerability reporting is enabled. Do not disclose sensitive details in public issues. Enable the private reporting feature immediately after the repository becomes public.

## Local browser access

The workspace launcher generates an ephemeral API credential
when none is supplied. The restricted browser routes require
a loopback client, approved Host, same-origin Fetch Metadata,
a dedicated request header and an explicit route/method allowlist.
Conflicting API credentials are rejected.

The internal gateway still enforces authentication, request
size limits and rate limits. The generated key is not sent
in static browser assets.

This is a trusted-local-computer access model, not user
authentication or isolation between local operating-system
processes. Non-browser local clients can construct the required
headers. Do not expose the service through a reverse proxy,
public interface or untrusted shared environment.
