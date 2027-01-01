# Case Study: Turkish Morphological Negation

## Project
ERNESTO v0.8.2

## Research Area
- Computational morphology
- Multilingual translation quality assurance
- Linguistic error detection
- False positive reduction

## Problem

The initial polarity detector incorrectly flagged
a semantically correct Turkish translation.

Source:
Your subscription will not be renewed automatically.

Target:
Aboneliğiniz otomatik olarak yenilenmeyecektir.

The English source contained an explicit negation
marker, while the Turkish target expressed negation
through verbal morphology.

## Root Cause

The lexical polarity detector lacked coverage
for Turkish negative future constructions.

## Intervention

A constrained morphological surface-pattern rule
was introduced to recognize selected Turkish
negative future forms, including personal and
copular suffixes.

## Evaluation

Six multilingual regression examples were assessed
using the hybrid pipeline through the API.

| Metric | Before | After |
|---|---:|---:|
| Precision | 0.8000 | 1.0000 |
| Recall | 1.0000 | 1.0000 |
| F1 | 0.8889 | 1.0000 |
| Accuracy | 0.8333 | 1.0000 |
| False Positives | 1 | 0 |
| False Negatives | 0 | 0 |

## Engineering Validation

- 252 passing unit tests
- 16 additional Turkish regression tests
- Real neural inference
- Human approval preserved
- No automatic translation modification

## Human-Centered Implications

Reducing unnecessary alerts may reduce avoidable
review effort for professional translators.

Actual workload reduction has not yet been measured.

## Limitations

The evaluation dataset was used during development.
It does not constitute independent validation.

The implementation is a limited surface-form
heuristic, not a comprehensive morphological analyzer.

Further evaluation must investigate:

- Negation scope
- Double negation
- Negative ability constructions
- Compound verbal forms
- Morphological ambiguity
- Domain-specific language
- Independent multilingual datasets

## Reproducibility

Relevant modules:

- ernesto_polarity.py
- test_turkish_negation.py
- ernesto_api.py

Regression report:

research/benchmark/results/negation_v082_20261231_002147_878817.json
