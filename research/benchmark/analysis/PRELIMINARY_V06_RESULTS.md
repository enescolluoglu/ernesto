# ERNESTO v0.6 — Preliminary Evaluation

Date: 2026-12-30T23:56:52.072766+00:00

## Dataset

- 50 synthetic translation segments.
- Five target languages.
- Ten shared English source sentences.
- 20 correct and 30 erroneous translations.
- Provisional author-generated labels.
- No independent expert validation.

## Results

| Metric | Value |
|---|---:|
| TP | 20 |
| TN | 20 |
| FP | 0 |
| FN | 10 |
| precision | 1.0 |
| recall | 0.6666666666666666 |
| f1 | 0.8 |
| accuracy | 0.8 |
| segments | 50 |

## Ablation Study

| Disabled engine | F1 | F1 contribution |
|---|---:|---:|
| english_residue | 0.6666666666666666 | 0.13333333333333341 |
| semantic | 0.8 | 0.0 |
| structural | 0.5 | 0.30000000000000004 |
| terminology | 0.7755102040816326 | 0.02448979591836742 |

## False Negatives

- EVAL-0031: tr — negation_reversal
- EVAL-0032: de — negation_reversal
- EVAL-0033: fr — negation_reversal
- EVAL-0034: es — negation_reversal
- EVAL-0035: it — negation_reversal
- EVAL-0041: tr — omission
- EVAL-0042: de — omission
- EVAL-0043: fr — omission
- EVAL-0044: es — omission
- EVAL-0045: it — omission

## Limitations

This is a small synthetic development benchmark.
Results cannot establish general translation QA accuracy.
Language variants share source sentences.
Reference labels require independent validation.
Binary detection does not establish category accuracy.
Future development must use a separate held-out dataset.

## Engineering Priorities

- Negation and polarity preservation.
- Semantic omission detection.
- Contextual semantic assessment.
- Independent evaluation and annotation.

## Reproducibility

- research/benchmark/datasets/evaluation_v06_50.json: SHA-256 38791bc40f13cf15ae0d6bfa180a28e0ee8c432ede478c8ff2a15da1cbef0b40
- research/benchmark/results/evaluation_v06_50.json: SHA-256 eba2ebe06bd707b60ea1178f4dc35b2a577efb6803e8bed42b5060f43de5d05f
