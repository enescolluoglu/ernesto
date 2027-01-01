# ERNESTO — System Architecture

Version: 0.5
Status: Research Prototype
License: MIT

## 1. System Overview

ERNESTO is a rule-based translation quality
assurance and selective repair system designed
for localization engineering workflows.

The current implementation operates offline
using Python and its standard library.

Its primary objectives are:

- Detect structural translation risks.
- Identify selected semantic inconsistencies.
- Generate conservative repair proposals.
- Prevent detectable repair regressions.
- Preserve original translations.
- Produce reproducible evaluation reports.

## 2. Architectural Components

### 2.1 Structural QA Engine

Module: ernesto_v02.py

Core interfaces:

- classify()
- audit()
- render()

Responsibilities:

- Detect untranslated English content.
- Recognize protected content.
- Apply language-specific checks.
- Generate structural audit records.

### 2.2 Semantic QA Engine

Module: ernesto_v03.py

Core interfaces:

- detect()
- audit()

Responsibilities:

- Apply rule-based semantic checks.
- Detect selected terminology inconsistencies.
- Evaluate temporal expressions.
- Incorporate domain-specific rules.
- Extend structural QA results.

This module does not perform general semantic
understanding or neural similarity estimation.

### 2.3 Selective Repair Engine

Module: ernesto_v04.py

Core interfaces:

- signature()
- signals()
- propose()
- validate()
- repair()

Responsibilities:

- Generate narrowly scoped repair proposals.
- Compare protected content and numeric signatures.
- Detect newly introduced QA signals.
- Reject proposals without measurable improvement.
- Preserve the original translation.

Repair rules currently cover selected German
and Turkish expressions in the software domain.

### 2.4 Evaluation Engine

Module: benchmark_v05.py

Core interfaces:

- metrics()
- evaluate()

Responsibilities:

- Evaluate binary error detection.
- Calculate confusion matrix counts.
- Calculate precision, recall and F1 score.
- Compare supplied prior flags with v0.2 and v0.3.
- Record repair proposals for case-level review.
- Generate evaluation reports.

Repair quality is not independently established
by the binary detection metrics.

## 3. Module Dependencies

    benchmark_v05
        |-- ernesto_v02
        |-- ernesto_v03
        |       |-- ernesto_v02
        |-- ernesto_v04
                |-- ernesto_v03
                |-- ernesto_v02

The current implementation uses direct imports
between versioned modules.

A modular package architecture is planned
to improve maintainability and extensibility.

## 4. Processing Pipeline

    JSON Translation Records
              |
              v
       Structural QA
              |
              v
        Semantic QA
              |
              v
       Repair Proposal
              |
              v
     Regression Validation
              |
              v
        Audit Records
              |
              v
       JSON / CSV / HTML

Human review is required before accepting
repair proposals.

The current system does not implement an
interactive approval interface.

## 5. Repair Validation

A candidate must satisfy the following checks:

1. It must not be empty or unchanged.
2. Its structural signature must match
   the source and original translation.
3. It must not introduce new detected QA signals.
4. It must remove at least one existing signal.

A successful validation indicates compliance
with known checks, not proof of semantic accuracy.

The original translation remains unchanged.

## 6. Evaluation Architecture

The evaluation workflow uses:

- benchmark.json
- benchmark_v05.py
- audit_v05/metrics.json
- audit_v05/cases.json
- audit_v05/review.csv
- audit_v05/report.html

The current benchmark contains synthetic cases
with author-provided labels.

The supplied prior flags are fixtures rather
than independently reproduced v0.1 predictions.

Independent evaluation remains a future milestone.

## 7. Architectural Limitations

- Limited language and domain coverage.
- Narrow rule-based semantic detection.
- Limited repair rules.
- Direct dependencies between versioned modules.
- No centralized configuration.
- No interactive human approval workflow.
- No external API or TMS integration.
- No neural semantic similarity component.
- No independently adjudicated benchmark.

## 8. Security and Reliability

Existing safeguards include:

- Preservation of original translations.
- Protected-content and numeric checks.
- HTML escaping in generated audit reports.
- CSV formula-prefix protection in v0.4.

Outstanding engineering tasks include:

- Consistent CSV export protection.
- Empty dataset handling.
- Comprehensive input validation.
- Automated integration testing.
- Security review before deployment.

## 9. Verification Status

The existing test suite contains 37 unit tests.

All 37 tests passed in two observed executions.

Passing unit tests do not establish production
readiness or general translation accuracy.

## 10. Planned Architecture Evolution

Future development will introduce:

- Modular package architecture.
- Centralized configuration.
- MQM-aligned error classification.
- Contextual semantic similarity.
- Independent evaluation datasets.
- API and TMS integration.
- Human-in-the-loop review.
- Interactive web interface.
- Automated testing and deployment workflows.

These components are planned, not implemented.

