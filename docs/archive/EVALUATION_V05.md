# ERNESTO — Evaluation Methodology

Version: 0.5
Status: Preliminary Research Evaluation

## 1. Evaluation Objectives

The evaluation framework measures the
ability of ERNESTO to identify translation
segments containing labeled errors.

Primary objectives:

- Establish reproducible baseline metrics.
- Compare detection stages.
- Identify false positives and negatives.
- Document limitations.
- Support future controlled experiments.

## 2. Evaluation Components

Implementation:

- benchmark_v05.py

Dataset:

- benchmark.json

Generated outputs:

- audit_v05/metrics.json
- audit_v05/cases.json
- audit_v05/review.csv
- audit_v05/report.html

## 3. Current Benchmark Dataset

The current benchmark contains:

- 36 synthetic translation segments.
- 19 error-positive segments.
- 17 error-negative segments.

Gold labels were supplied during
benchmark construction.

The dataset is not an independently
adjudicated evaluation corpus.

## 4. Evaluation Stages

### Supplied Prior Flags

Existing flags are used as a comparison
condition.

These flags are fixtures rather than
independently reproduced predictions
from an earlier detection engine.

### Structural Detection

The v0.2 engine evaluates structural
and untranslated-content signals.

### Combined Detection

The v0.3 engine extends structural
results with semantic QA rules.

### Selective Repair

The v0.4 engine contributes repair
proposals and validation states.

Repair quality requires a separate
evaluation methodology.

## 5. Binary Classification

True Positive (TP):
An error-positive segment is flagged.

False Positive (FP):
An error-negative segment is flagged.

True Negative (TN):
An error-negative segment is unflagged.

False Negative (FN):
An error-positive segment is unflagged.

## 6. Evaluation Metrics

Precision = TP / (TP + FP)

Recall = TP / (TP + FN)

F1 = 2 * Precision * Recall /
     (Precision + Recall)

Zero-denominator conditions must
be handled explicitly.

## 7. Recorded Baseline Results

| Stage | Precision | Recall | F1 |
|---|---:|---:|---:|
| Prior flags | 100% | 10.53% | 19.05% |
| v0.2 | 100% | 36.84% | 53.85% |
| v0.3 | 100% | 68.42% | 81.25% |

Combined detection confusion matrix:

- TP: 13
- FP: 0
- TN: 17
- FN: 6

These results describe the current
synthetic benchmark only.

They must not be interpreted as
general translation accuracy.

## 8. Interpretation

Combined structural and semantic
detection identifies more labeled
errors than structural detection alone
on the current benchmark.

No false positives were observed
within the 17 error-negative cases.

This does not establish a zero
false-positive rate on unseen data.

Six labeled errors remain undetected.

## 9. Repair Evaluation

Binary detection metrics do not
establish repair correctness.

Future repair evaluation must include:

- Human-verified semantic accuracy.
- Grammatical correctness.
- Terminological consistency.
- Protected-content preservation.
- Newly introduced errors.
- Residual errors.
- Repair coverage.
- Human acceptance rate.

Validated proposals must not be
counted as correct repairs without
independent linguistic assessment.

## 10. Independent Evaluation Protocol

Future evaluation will separate:

- Development data.
- Validation data.
- Held-out test data.

The held-out test set must not be used
for rule development, model selection
or threshold tuning.

Dataset versions and provenance
must be recorded.

Potential overlap and near-duplicate
cases must be examined.

## 11. Annotation Protocol

Future benchmark annotations should
include:

- Source language.
- Target language.
- Domain.
- Error category.
- Error severity.
- Error location.
- Annotator rationale.
- Adjudicated label.

MQM-aligned classification will be
investigated through academic research.

Multiple qualified annotators should
be used where feasible.

Annotator disagreement and adjudication
procedures must be documented.

## 12. Future Experimental Design

Planned comparisons include:

- Rule-based detection baseline.
- Contextual semantic evaluation.
- Hybrid rule-based and neural detection.
- Domain-sensitive terminology checks.
- Selective repair strategies.
- Human-in-the-loop review.

Each experiment must record:

- Research hypothesis.
- Supporting academic references.
- Dataset version.
- Software version.
- Configuration.
- Baseline results.
- Experimental results.
- Failure cases.
- Known limitations.

## 13. Statistical Evaluation

Future evaluations should investigate:

- Confidence intervals.
- Per-language performance.
- Per-domain performance.
- Per-category performance.
- Threshold sensitivity.
- Precision-recall trade-offs.
- Paired system comparisons.
- Annotation agreement.

Statistical methods must be selected
according to the evaluation design
and available sample size.

## 14. Threats to Validity

- Small synthetic benchmark.
- Author-provided gold labels.
- Potential development-data bias.
- Limited language coverage.
- Limited domain coverage.
- Narrow error category coverage.
- Binary segment-level classification.
- No independent repair adjudication.
- No production-environment evaluation.

## 15. Research Sources

Future evaluation methods will prioritize:

- Verified publications by
  Konstantin Savenkov.
- Current localization engineering research.
- Current language engineering research.
- Machine translation evaluation research.
- Quality estimation research.
- Automatic post-editing research.

Specific publications must be verified
and recorded in the project bibliography.

## 16. Reproducibility

Run the existing unit tests:

    python3 -m unittest -v

Benchmark execution instructions must
be verified against the current CLI
before publication.

Generated reports, software versions
and dataset versions should be retained.

## 17. Release Criteria

Before professional release:

- Complete independent evaluation.
- Document annotation methodology.
- Verify repair quality separately.
- Analyze false positives and negatives.
- Report relevant uncertainty.
- Reproduce evaluation results.
- Document all major limitations.

No production-readiness claim is made
for the current research prototype.
