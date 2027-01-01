# ERNESTO — Data Flow Documentation

> Historical v0.5 design record. For the current release candidate, see [Architecture](../ARCHITECTURE.md) and [Project status](../PROJECT_STATUS.md). Statements below describe the earlier implementation.


Version: 0.5
Status: Research Prototype

## 1. Input Data

ERNESTO accepts JSON arrays containing
translation records.

Core input fields:

| Field | Type | Description |
|---|---|---|
| source | string | English source text |
| after | string | Target translation |
| lang | string | Target language code |
| after_flags | array | Existing QA flags |

Benchmark records additionally contain
a gold_error label for evaluation.

Example:

```json
{
  "source": "Your subscription will expire in 5 days.",
  "after": "Ihr Abonnement wird in 5 Tagen ablaufen.",
  "lang": "de",
  "after_flags": []
}
```

## 2. Input Validation

The structural audit validates the input
collection and required record fields.

Unsupported target languages and invalid
records can raise validation errors.

A formal shared JSON schema is not yet
implemented.

## 3. Structural Processing

Module: ernesto_v02.py

The structural engine examines source and
target content and assigns QA classifications.

Protected content is considered during
structural classification.

The resulting audit records are passed to
the semantic processing layer.

## 4. Semantic Processing

Module: ernesto_v03.py

The semantic engine extends structural
audit results with rule-based semantic
and domain-sensitive checks.

The resulting records contain semantic
QA information and a v03_status field.

This is deterministic rule-based processing,
not neural semantic inference.

## 5. Repair Proposal Generation

Module: ernesto_v04.py

Flagged records are considered for repair.

The current proposal mechanism uses narrow
replacement rules for German and Turkish
within the software domain.

Records outside supported repair conditions
retain their original translation.

## 6. Regression Validation

A changed candidate is evaluated using:

- Protected-content signatures.
- Numeric-token signatures.
- Known product-name signatures.
- Existing QA categories.
- Newly introduced QA categories.
- Removal of existing QA signals.

A proposal is rejected when validation fails.

Successful validation does not establish
semantic equivalence or human approval.

## 7. Repair Output States

Proposed:
A changed candidate passes known checks.

Rolled back:
A changed candidate fails validation.

Manual review:
A flagged record has no supported repair.

Unflagged:
No relevant QA flag was assigned.

The final_translation field preserves
the original target in every state.

## 8. Audit Output

The v0.4 workflow generates:

- audit_v04/results.json
- audit_v04/review.csv
- audit_v04/report.html

Repair-related output fields include:

- proposal
- repair_status
- validation
- remaining_signals
- final_translation

The CSV output also provides human_label
and notes columns for manual review.

No interactive approval mechanism is
implemented in the current version.

## 9. Benchmark Data Flow

Module: benchmark_v05.py

The evaluation engine reads benchmark.json
and executes the structural, semantic
and repair workflows.

Gold error labels are compared with
binary detection predictions.

Evaluated detection stages:

- Supplied prior flags.
- v0.2 structural detection.
- v0.3 combined detection.

The repair workflow contributes proposals
and repair status to case-level records.

Repair accuracy is not measured by the
binary detection metrics.

## 10. Evaluation Outputs

The benchmark workflow generates:

- audit_v05/metrics.json
- audit_v05/cases.json
- audit_v05/review.csv
- audit_v05/report.html

Reported metrics:

- True positives
- False positives
- True negatives
- False negatives
- Precision
- Recall
- F1 score

## 11. Data Integrity

Original target translations are preserved.

Repair candidates are stored separately
from final translations.

Generated audit reports support traceability.

The current implementation does not provide
immutable audit storage, database persistence
or formal dataset version tracking.

## 12. Known Data Flow Risks

- Limited input schema enforcement.
- Empty input handling requires review.
- Inconsistent CSV formula-prefix protection.
- Fixed output paths can overwrite reports.
- Limited repair language and domain coverage.
- No interactive human approval interface.

These risks must be addressed before
production deployment.

## 13. Planned Data Flow Improvements

- Shared input and output schemas.
- Centralized validation.
- Dataset versioning and provenance.
- Independent benchmark datasets.
- Structured error taxonomy.
- Human approval and rejection records.
- API request and response models.
- Consistent secure export handling.

## 14. Research Traceability

Future data flow changes must document:

- Supporting academic references.
- Research hypotheses.
- Implementation decisions.
- Evaluation methodology.
- Experimental results.
- Known limitations.

The existing prototype must not be
retroactively attributed to research
that was not used during its development.
