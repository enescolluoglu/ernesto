# Case Study: Semantic Similarity and Translation Accuracy

## Project

ERNESTO v0.8.3

## Research Question

To what extent can multilingual sentence embeddings
reliably distinguish linguistic accuracy from semantic
proximity in translation quality assurance?

## Model

sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

## Source Segment

Your subscription will be renewed.

## Turkish Observation

Original:
Aboneliğiniz yeniden başlatılacaktır.

Proposed:
Aboneliğiniz yenilenecektir.

Original similarity: 0.876374
Proposed similarity: 0.857179
Difference: -0.019195

The proposed translation addresses the contextual
distinction between renewal and restarting.

Despite this linguistic improvement, cosine
similarity decreased.

## German Observation

Original:
Ihr Abonnement wird neu gestartet.

Proposed:
Ihr Abonnement wird erneuert.

Original similarity: 0.595465
Proposed similarity: 0.705518
Difference: +0.110053

The German correction increased cosine similarity.

## Engineering Implications

- Semantic similarity should be treated as evidence.
- Linguistic validation remains necessary.
- Repair proposals require human approval.
- Similarity thresholds require empirical calibration.
- Cross-linguistic behavior requires investigation.

## Human-Centered Implications

Professional translators retain decision authority.

Automated quality signals should support linguistic
judgment and preserve reviewer autonomy.

## Limitations

These observations involve two translation pairs
and one multilingual embedding model.

No general statistical conclusions can be drawn.

The similarity tolerance of 0.05 is experimental
and has not been independently calibrated.

## Future Research

- Larger multilingual evaluation corpus
- Independent linguistic annotation
- Alternative embedding models
- Translation-specific evaluation metrics
- False positive workload analysis
- Human evaluation of repair quality

## Research Status

Exploratory engineering observation.
Independent validation and literature review pending.
