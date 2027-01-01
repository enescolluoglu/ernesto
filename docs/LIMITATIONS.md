# Current limitations and risk register

ERNESTO v0.9.7-dev is a research prototype for local use. Each limitation below applies to the current implementation, regardless of passing tests.

| Area | Limitation and mitigation |
|---|---|
| Generalization | WMT2020 EN–DE F1 24.06% and recall 16%; no broad accuracy claim. Expand coverage and evaluate on independent authentic corpora. |
| Synthetic data | Rule-aware provisional labels, small and balanced samples, no independent adjudication. Obtain permissions, blind multilingual annotation and uncertainty estimates. |
| Semantics | Embedding similarity alone cannot determine semantic equivalence, adequacy, factual accuracy or contradictions. Flagging is guidance. |
| Polarity | Selected multilingual surface/morphological heuristics can miss scope, idioms and modality. Add context-aware validation only after independent testing. |
| Domain/languages | EN → TR/DE/FR/ES/IT; default software domain; performance varies. No general multilingual or specialized-domain guarantee. |
| Formats | Read-only supported subsets; complex XLIFF/TMX inline structures, advanced TBX and plural/fuzzy PO require care; JSON object strings only. No CAT/TMS vendor integration or writeback. |
| Consistency | Duplicate/variant signals are candidates, not inherently errors; limited document context. |
| Repair | Narrow pattern coverage; accepted proposals can still contain linguistic errors; always require human review. |
| Terminology | Exact normalized TBX matching, configured lexical rules; no automatic concept extraction or universal morphology. Standalone segment repair does not receive uploaded TBX constraints. |
| Security | Local key and one worker; no network deployment, external identity, per-user authorization, at-rest encryption, independent penetration test or production threat assessment. |
| Privacy | Review storage contains source/target text and reviewer metadata. Protect the local directory (OS permissions), and do not share exported JSON without authorization. |
| Reproducibility | Platform-specific hash locks for tested targets; current model pinned, historical experiment revision not fully verified. Public dataset subset excludes four development files pending rights review. |
| Operations | CPU inference, serial lock, size/rate limits. No production throughput, SLA, or scalability assurance. |
| Human factors | False alerts impose review effort; reviewer authority is preserved. No evidence yet of real workflow productivity gains or fair deployment outcomes. |

The release is not a replacement for qualified translators or an MQM-certified tool. Review results must be interpreted by a linguist. See [evaluation](EVALUATION.md), [technical checkpoint](TECHNICAL_CHECKPOINT_V097.md) and [historical limitations](archive/LIMITATIONS_V05.md).
