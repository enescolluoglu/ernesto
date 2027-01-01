# ERNESTO — System Limitations

Version: 0.5
Status: Research Prototype

## 1. Purpose

This document identifies the current
technical, linguistic, methodological
and operational limitations of ERNESTO.

It establishes a transparent foundation
for future research and engineering work.

## 2. Linguistic Limitations

The current system relies primarily
on deterministic linguistic heuristics.

Its detection capabilities are limited
to implemented lexical and semantic
patterns.

The system cannot reliably identify
all instances of:

- Mistranslation.
- Omission.
- Addition.
- Negation errors.
- Grammatical errors.
- Register inconsistency.
- Stylistic inconsistency.
- Cultural inappropriateness.
- Discourse-level inconsistency.
- Context-dependent ambiguity.

## 3. Semantic Limitations

The current implementation does not
include a general-purpose neural
semantic evaluation model.

It cannot establish complete semantic
equivalence between source and target.

Semantic rules detect predefined
patterns rather than unrestricted
meaning discrepancies.

## 4. Contextual Limitations

Context handling is primarily based
on predefined domain information
and segment-level linguistic patterns.

The system does not currently model:

- Document-level context.
- Cross-segment consistency.
- Translation memory context.
- User intent.
- Audience characteristics.
- Pragmatic meaning.
- Long-range linguistic dependencies.

## 5. Language Coverage

Current detection coverage focuses on
English source content and selected
European target languages.

Detection effectiveness may vary
substantially between languages.

Repair coverage is narrower than
detection coverage.

Language-independent performance
has not been established.

## 6. Terminology Limitations

The current terminology mechanism
relies on predefined linguistic patterns
and protected vocabulary.

The system does not currently provide:

- Dynamic terminology extraction.
- External terminology databases.
- Enterprise termbase integration.
- Multilingual concept alignment.
- General terminology consistency checks.

## 7. Repair Limitations

The repair engine uses narrow
replacement rules.

It cannot perform unrestricted
automatic post-editing.

A candidate passing regression checks
may still contain undetected errors.

The system cannot guarantee:

- Complete semantic preservation.
- Grammatical correctness.
- Stylistic improvement.
- Terminological appropriateness.
- Absence of newly introduced errors.

Repair proposals require human review.

## 8. Evaluation Limitations

The current benchmark contains
36 synthetic translation segments.

Its limitations include:

- Small sample size.
- Author-provided labels.
- Limited linguistic diversity.
- Limited domain diversity.
- Potential development-data bias.
- No independent adjudication.
- No production-scale evaluation.

Recorded benchmark metrics must not
be generalized to unseen translations.

## 9. Statistical Limitations

Current evaluation focuses on
binary classification metrics.

The current results do not establish:

- Statistical significance.
- Population-level performance.
- Cross-domain generalization.
- Cross-language generalization.
- Calibrated prediction confidence.
- Robustness against distribution shift.

Future experiments must report
appropriate measures of uncertainty.

## 10. Architectural Limitations

The prototype consists of
version-specific Python modules.

Future architectural work includes:

- Modular package organization.
- Shared data models.
- Centralized configuration.
- Standardized error handling.
- Extensible detection interfaces.
- Extensible repair interfaces.
- Dependency management.
- Automated integration testing.

## 11. Scalability Limitations

Large-scale processing performance
has not been systematically evaluated.

The current prototype does not
establish production-level guarantees
for:

- Processing throughput.
- Memory consumption.
- Concurrent execution.
- Distributed processing.
- Request latency.
- Fault tolerance.
- Service availability.

## 12. Integration Limitations

The current prototype does not
provide production-ready integrations
with:

- Translation Management Systems.
- Computer-Assisted Translation tools.
- Machine translation providers.
- Large language model providers.
- External terminology services.
- Enterprise authentication systems.

A formal public API is not yet
implemented.

## 13. Security Limitations

The system has not undergone
a comprehensive security audit.

Areas requiring further review include:

- Input validation.
- Malformed data handling.
- CSV formula injection.
- Output encoding.
- File handling.
- Resource exhaustion.
- Sensitive translation content.
- Future API authentication.
- Future external model integrations.

Production deployment requires
additional security controls.

## 14. Human Review Limitations

Current audit outputs support
manual linguistic inspection.

However, the prototype does not
currently provide:

- Interactive review dashboards.
- Reviewer authentication.
- Approval workflows.
- Reviewer disagreement resolution.
- Persistent review histories.
- Automated publication controls.

## 15. Research Limitations

The existing prototype must not
be presented as academically validated.

Future research will prioritize:

- Verified academic publications by
  Konstantin Savenkov.
- Current language engineering research.
- Current localization engineering research.
- Machine translation quality estimation.
- Automatic post-editing.
- Multilingual semantic evaluation.
- Human-in-the-loop systems.

All research claims must be supported
by verified references and documented
experimental evidence.

## 16. Production Readiness

ERNESTO v0.5 is a research prototype.

It is not currently established as:

- A production-ready enterprise service.
- A certified translation QA system.
- A general-purpose semantic evaluator.
- A fully autonomous repair system.
- A replacement for professional linguists.

## 17. Mitigation Roadmap

| Limitation | Planned mitigation |
|---|---|
| Narrow semantic rules | Contextual semantic evaluation |
| Limited terminology coverage | Extensible terminology engine |
| Small synthetic benchmark | Independent multilingual benchmark |
| Limited error taxonomy | MQM-aligned classification |
| Narrow repair coverage | Constrained repair research |
| No confidence calibration | Threshold and calibration experiments |
| Version-specific architecture | Modular package refactoring |
| No public API | Standardized API development |
| Limited human oversight | Interactive review workflow |
| Unverified scalability | Performance and load testing |
| Security limitations | Security review and hardening |

These mitigations represent planned
development rather than implemented
capabilities.

## 18. Scientific Transparency

Negative experimental results must
be documented alongside improvements.

Unsupported performance claims
must not be published.

Known limitations must remain visible
in technical documentation, research
reports and public release materials.

This document must be updated whenever
the system architecture, evaluation
methodology or supported capabilities
change.
