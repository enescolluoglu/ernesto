# ERNESTO — Architecture Decision Records

> Historical v0.5 design record. For the current release candidate, see [Architecture](../ARCHITECTURE.md) and [Project status](../PROJECT_STATUS.md). Statements below describe the earlier implementation.


Version: 0.5
Status: Research Prototype

## 1. Purpose

Architecture Decision Records document
significant engineering decisions,
their context, alternatives, trade-offs
and validation requirements.

Existing implementation decisions are
documented retrospectively.

Proposed decisions remain subject to
research and experimental validation.

---

## ADR-001: Python-Based Implementation

Status: Implemented

### Context

ERNESTO requires text processing,
linguistic analysis, automated testing
and structured evaluation.

### Decision

Use Python as the primary implementation
language.

Maintain a standard-library-only
implementation for the initial prototype.

### Rationale

- Accessibility for NLP development.
- Rapid experimental iteration.
- Cross-platform execution.
- Straightforward automated testing.
- Minimal initial dependency requirements.

### Alternatives

- Java.
- JavaScript or TypeScript.
- Rust.
- Python with external NLP frameworks.

### Trade-offs

The standard library simplifies initial
execution but limits access to advanced
linguistic and neural processing tools.

### Future Review

External dependencies may be introduced
when justified by research, performance
and maintainability requirements.

---

## ADR-002: Layered QA Architecture

Status: Implemented

### Context

Translation errors involve different
linguistic and structural characteristics.

A single detection mechanism cannot
reliably address every error category.

### Decision

Separate structural QA from semantic QA.

Extend structural audit results through
a dedicated semantic processing layer.

### Rationale

- Improved separation of concerns.
- Easier rule-level debugging.
- More interpretable detection signals.
- Independent component evaluation.
- Incremental development.

### Alternatives

- A single monolithic QA engine.
- Neural-only evaluation.
- External LLM-only evaluation.

### Trade-offs

Multiple layers introduce coordination
requirements and potential duplication.

Existing layers remain heuristic.

### Validation

Future experiments must evaluate the
individual contribution of each layer.

---

## ADR-003: Selective Repair

Status: Implemented

### Context

Unrestricted translation correction
can introduce new linguistic errors.

### Decision

Generate repair proposals only for
explicitly supported patterns.

Validate candidates before exposing
them as reviewable proposals.

### Rationale

- Conservative intervention.
- Predictable behavior.
- Improved traceability.
- Reduced uncontrolled modification.
- Explicit handling of unsupported cases.

### Alternatives

- Unrestricted automatic post-editing.
- Full translation regeneration.
- Detection-only processing.

### Trade-offs

Conservative repair reduces coverage.

Passing implemented validation checks
does not guarantee linguistic correctness.

### Validation

Repair quality must be independently
evaluated through human assessment.

---

## ADR-004: Non-Destructive Processing

Status: Implemented

### Context

Translation modification may introduce
semantic or operational regressions.

### Decision

Preserve the original translation.

Store repair candidates separately.

Do not automatically publish proposals.

### Rationale

- Original data preservation.
- Auditability.
- Reviewer control.
- Reduced unintended modification.
- Support for future approval workflows.

### Alternatives

- Automatic replacement.
- In-place editing.
- Unrestricted correction pipelines.

### Trade-offs

Separate candidate storage increases
review and data management requirements.

### Future Review

Introduce explicit acceptance and
rejection records when implementing
the human review interface.

---

## ADR-005: Reproducible Evaluation

Status: Preliminary implementation

### Context

Detection improvements require
measurable performance comparisons.

### Decision

Use labeled benchmark records and
binary classification metrics.

Record precision, recall, F1 and
confusion matrix counts.

### Rationale

- Reproducible baseline comparisons.
- Transparent error analysis.
- Measurable development progress.
- Identification of missed detections.

### Alternatives

- Informal manual testing only.
- Accuracy as the sole metric.
- External evaluation scores only.

### Trade-offs

Binary classification does not capture
the full complexity of translation quality.

The current synthetic dataset is small
and independently unverified.

### Future Review

Introduce independent datasets,
MQM-aligned annotation, uncertainty
estimation and separate repair evaluation.

---

## ADR-006: Modular Package Architecture

Status: Proposed

### Context

The current implementation uses
version-specific Python scripts.

Future development requires improved
maintainability and extensibility.

### Proposed Decision

Refactor the prototype into a modular
Python package with explicit interfaces.

Potential components include:

- Core data models.
- Input validation.
- Structural QA.
- Semantic QA.
- Terminology management.
- Repair processing.
- Evaluation.
- Reporting.
- API services.

### Alternatives

- Continue version-specific scripts.
- Adopt a monolithic application.
- Introduce independent microservices.

### Expected Benefits

- Improved testability.
- Reduced implementation duplication.
- Explicit component boundaries.
- Easier integration.
- Centralized configuration.

### Risks

Refactoring may introduce regressions
or change established behavior.

### Validation Requirements

Preserve existing verified behavior
through regression tests.

Do not remove existing versioned
implementations before establishing
a reproducible baseline.

---

## ADR-007: Hybrid Semantic Evaluation

Status: Research candidate

### Context

Rule-based detection has limited
coverage of unrestricted linguistic errors.

### Proposed Direction

Investigate combining deterministic
linguistic rules with contextual
multilingual semantic models.

### Alternatives

- Rule-based evaluation only.
- Embedding-based evaluation only.
- Reference-free quality estimation.
- LLM-based evaluation.
- Hybrid evaluation architectures.

### Potential Benefits

- Broader semantic error coverage.
- Improved contextual sensitivity.
- Complementary detection mechanisms.

### Risks

- Model bias.
- False positives.
- Computational cost.
- Poor confidence calibration.
- Domain-specific performance degradation.
- Reduced interpretability.
- External dependency requirements.

### Validation Requirements

Conduct a verified literature review.

Compare candidate methods against
the existing rule-based baseline.

Use independent evaluation data.

No neural architecture is selected
or academically validated at this stage.

---

## ADR-008: Research-Driven Engineering

Status: Accepted project policy

### Context

ERNESTO aims to combine practical
language engineering with transparent
scientific evaluation.

### Decision

Ground future significant engineering
decisions in verified academic research
and reproducible experimental evidence.

### Priority Research Sources

- Verified academic publications by
  Konstantin Savenkov.
- Current localization engineering research.
- Current language engineering research.
- Computational linguistics research.
- Machine translation evaluation research.
- Quality estimation research.
- Automatic post-editing research.

### Research Requirements

For every relevant publication, record:

- Author names.
- Publication title.
- Publication year.
- Publication venue.
- DOI or persistent source URL.
- Research methodology.
- Relevant findings.
- Reported limitations.
- Applicability to ERNESTO.

### Engineering Traceability

Every research-driven implementation
should connect:

Academic reference
    -> Research finding
    -> Engineering hypothesis
    -> Implementation
    -> Controlled evaluation
    -> Documented conclusion

### Scientific Integrity

Do not fabricate academic references.

Distinguish peer-reviewed publications,
preprints and industry technical reports.

Do not attribute existing implementation
decisions to previously unused research.

Document unsuccessful experiments.

Do not claim general improvements
without sufficient experimental evidence.

---

## Decision Lifecycle

Proposed:
A decision is under consideration.

Research candidate:
A decision requires literature review
and experimental investigation.

Accepted:
A project decision or policy is approved.

Implemented:
A decision is reflected in the software.

Validated:
A decision is supported by appropriate
documented verification or evaluation.

Superseded:
A newer decision replaces an earlier one.

## Maintenance Policy

Architecture decisions must be reviewed
when significant changes occur.

Historical decisions should remain
available for engineering traceability.

Each new decision should document:

- Context.
- Decision.
- Alternatives.
- Rationale.
- Consequences.
- Supporting evidence.
- Validation requirements.
- Current status.
