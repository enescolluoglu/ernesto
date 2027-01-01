# ERNESTO — Selective Repair Engine

> Historical v0.5 design record. For the current release candidate, see [Architecture](../ARCHITECTURE.md) and [Project status](../PROJECT_STATUS.md). Statements below describe the earlier implementation.


Version: 0.5
Implementation: ernesto_v04.py
Status: Research Prototype

## 1. Purpose

The selective repair engine generates
conservative translation repair proposals
for supported linguistic error patterns.

The engine is designed to assist human
reviewers rather than autonomously publish
modified translations.

## 2. Design Principles

- Preserve the original translation.
- Restrict changes to supported patterns.
- Protect structural and numerical content.
- Reject detectable regressions.
- Require measurable signal improvement.
- Maintain traceable audit records.
- Require human review before acceptance.

## 3. Current Repair Scope

The current prototype contains three
narrow replacement rules targeting selected
German and Turkish translation patterns.

Repair coverage is restricted to supported
software-domain cases.

The engine does not provide general-purpose
automatic post-editing.

Unsupported errors require manual review.

## 4. Processing Stages

Stage 1:
Receive structural and semantic QA results.

Stage 2:
Determine whether a supported repair
proposal can be generated.

Stage 3:
Generate a candidate without modifying
the original translation.

Stage 4:
Evaluate structural signatures.

Stage 5:
Compare QA signals before and after repair.

Stage 6:
Accept or reject the candidate for review.

Stage 7:
Generate an audit record.

## 5. Structural Validation

Structural validation compares relevant
content signatures between source,
original target and proposed target.

Protected elements include:

- Protected tokens.
- Numerical tokens.
- Known product names.

The validation mechanism aims to detect
changes to protected information.

Passing these checks does not establish
complete structural or semantic equivalence.

## 6. Semantic Regression Validation

The original and proposed translations
are evaluated using existing QA rules.

A proposal must not introduce newly
detected QA categories.

A proposal must remove at least one
existing detected signal.

A reduction in detected signals does not
necessarily establish improved translation
quality.

Undetected regressions remain possible.

## 7. Candidate Rejection

A candidate can be rejected when:

- It is empty or unchanged.
- Protected signatures do not match.
- Numerical information changes.
- Known product information changes.
- New QA signals appear.
- No measurable signal improvement occurs.

Rejected proposals must not replace
the original translation.

## 8. Repair States

### Proposed

A supported candidate passes the
implemented validation checks.

This state indicates eligibility for
human review, not confirmed correctness.

### Rolled Back

A generated candidate fails one or
more implemented validation checks.

The original translation remains intact.

### Manual Review

A flagged translation has no supported
repair proposal.

### Unflagged

No relevant QA flag is assigned.

This state does not establish that the
translation is error-free.

## 9. Non-destructive Processing

The original translation is preserved
in the final_translation field.

Repair proposals are recorded separately.

The current prototype does not publish
or automatically apply accepted proposals.

## 10. Human Oversight

Human review is required to establish:

- Semantic accuracy.
- Terminological appropriateness.
- Contextual suitability.
- Grammatical correctness.
- Style and register consistency.
- Final acceptance or rejection.

The current implementation provides
review-oriented audit outputs.

An interactive human approval workflow
remains a planned feature.

## 11. Evaluation Requirements

Repair quality must be evaluated separately
from binary error detection performance.

Future evaluation should measure:

- Proposal generation coverage.
- Human-verified repair correctness.
- Regression frequency.
- Protected-content preservation.
- False repair proposals.
- Human acceptance rate.
- Residual translation errors.

These are proposed evaluation dimensions,
not currently validated performance claims.

## 12. Existing Test Coverage

The current repair test suite includes
cases involving:

- Brand preservation.
- Domain restrictions.
- Duplicate protected content.
- Newly introduced QA signals.
- Lack of measurable improvement.
- Numerical preservation.
- Placeholder preservation.
- Unchanged candidates.
- Renewal-related repairs.
- Pilot dataset processing.

Unit tests establish behavior for defined
cases rather than general repair accuracy.

## 13. Known Limitations

- Narrow rule coverage.
- Limited language coverage.
- Limited domain coverage.
- No general grammatical correction.
- No neural semantic equivalence checks.
- No document-level context.
- No independently verified repair accuracy.
- No interactive approval interface.
- No guarantee against undetected regressions.

## 14. Planned Research Extensions

Future development will investigate:

- Automatic Post-Editing (APE).
- Constrained translation generation.
- Multilingual semantic similarity.
- Quality Estimation (QE).
- MQM-aligned repair evaluation.
- Human-in-the-loop decision systems.
- Confidence calibration.
- Selective prediction and abstention.

Research-driven extensions must be
evaluated against the existing rule-based
prototype using documented experiments.

## 15. Research Traceability

Academic sources must be verified before
being used to justify engineering changes.

Future experiments must record:

- Research reference.
- Research hypothesis.
- Implementation method.
- Evaluation dataset.
- Baseline performance.
- Experimental results.
- Failure cases.
- Known limitations.

No academic validation is claimed for
the existing repair rules unless supported
by documented evidence.
