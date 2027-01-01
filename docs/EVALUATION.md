# Evaluation methodology and evidence

The objective is to identify error-positive translation segments for human review. A candidate flag is not a verified MQM error. Repair correctness is a separate outcome.

## Design

- **Development regression:** 50 examples (30 positive, 20 negative), five target languages, author-labelled. Historical recorded result 30 TP, 20 TN, 0 FP, 0 FN. The 36-record v0.5 benchmark and 100-record pilot are earlier development evidence. All four pending redistribution datasets (188 records) are omitted from the public snapshot; see [dataset manifest](../research/dataset_manifest.json).
- **Synthetic challenge:** `ernesto_research_corpus.py` makes 500 rule-aware examples: 200 calibration and 300 challenge. Exact source and family overlap between splits is checked, as is overlap with historical development sources. The threshold grid in `ernesto_academic.py` is selected on calibration data only, maximizing F1 with precision and lower-threshold tie-breaking. It compares deterministic, polarity and neural components and their union.
- **External WMT2020 EN–DE:** group annotations by translated system segment, require at least two raters with unanimous binary error labels, remove invalid or overlapping inputs, select at most one target variant per English source and cap each class at 100. The selected class balance and agreement filter make this an external sample, not representative population prevalence. Data require separate acquisition and are never republished here.
- **Fresh probe:** `ernesto_final_probe.py` generates 100 new synthetic records; the checkpoint compares the original fixed configuration with the earlier research-calibrated threshold. Post-hoc coverage and polarity variants remain experimental. Author-generated examples do not constitute independent expert validation.

## Metrics

Precision = TP/(TP+FP); recall = TP/(TP+FN); F1 = 2TP/(2TP+FP+FN). A zero denominator is undefined (represented by null). A positive prediction means a segment has at least one candidate. Additional internal measures count alerts per 100 segments and false alerts per 100 clean segments.

| Cohort | n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| Synthetic challenge, original calibrated | 300 | 72.91% | 98.67% | 83.85% |
| WMT2020 EN–DE, original calibrated | 200 | 48.48% | 16.00% | 24.06% |
| Fresh synthetic probe, original fixed | 100 | 69.23% | 72.00% | 70.59% |
| Fresh synthetic probe, prior calibrated | 100 | 66.67% | 84.00% | 74.34% |

Source: versioned [public aggregate checkpoint](../research/public_aggregates.json). These are archived observations, not measurements from this document or the Stage 7 UI tests. Rounded values are shown; JSON preserves full precision.

The external result reveals weak recall and low F1 on authentic MT output. Domain shift, category coverage, context dependence and agreement selection are plausible contributors, not independently established causal explanations. Do not report the 50-example regression as overall accuracy or claim a statistically significant improvement between different cohorts. The runtime threshold remains 0.65.

## Proposed independent evaluation protocol

1. Recruit qualified linguists for each language; provide agreed category and severity guidelines and access to relevant document context.
2. Freeze held-out records, domain and source-family groups before tuning. Record dataset rights, seed, split hashes, package/model revisions.
3. Blind annotators to detector output and other reviewers' labels. Capture error spans, category, severity and rationale; resolve disagreements separately. Report agreement and adjudication methodology.
4. Report per-language/category/domain metrics, false alerts and uncertainty (with clustered resampling if records share sources). Evaluate on natural prevalence as well as balanced challenge cohorts.
5. Evaluate repairs independently on human-verified correctness, introduced errors, omissions, protected-content preservation and acceptance. Never use review decisions as individual productivity scores.

## Reproducibility

The public tests use fixtures and mocks. They verify behavior without downloading the model or distributing the held-back corpus. The real-model workspace and file checks require the pinned model cache. Historical regression and academic runs require the locally retained development dataset and, for external runs, the relevant external-data snapshot; historical model revision is not fully verified. Do not run an experiment when the required data have not been lawfully obtained.

Relevant entry points: `benchmark_regression_v08.py`, `ernesto_academic.py` (optional `--with-external`), `ernesto_academic_checkpoint.py` (requires previous runs). Private outputs remain under `research/academic_v10/` or other ignored research-output paths. Refer to [model manifest](../research/model_manifest.json) for frozen default model identity, [references](RESEARCH_REFERENCES.md), and [archived v0.5 methodology](archive/EVALUATION_V05.md).
