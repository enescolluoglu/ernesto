"""Freeze research decisions, score a new authored probe, and write an honest report."""
import hashlib
import json
import os
from pathlib import Path
from datetime import datetime, timezone
from ernesto_academic import score, summarize, review_queue, save_json
from ernesto_final_probe import generate_probe, LANGS
from ernesto_research_corpus import generate

ROOT=Path(__file__).resolve().parent
DIR=ROOT/"research"/"academic_v10"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def table(rows):
    lines=["| Cohort and method | TP | TN | FP | FN | Precision | Recall | F1 | Accuracy |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    def f(v):
        return "N/A" if v is None else f"{v:.4f}" if isinstance(v,float) else str(v)
    for name,m in rows:
        lines.append("| "+name+" | "+" | ".join(f(m[k]) for k in ("TP","TN","FP","FN","precision","recall","f1","accuracy"))+" |")
    return "\n".join(lines)

def main():
    os.chdir(ROOT)
    os.environ["HF_HUB_OFFLINE"]="1"
    from ernesto_config import load_config
    from ernesto_pipeline import QualityPipeline
    from ernesto_neural import NeuralSemanticEngine
    from ernesto_polarity import assess_polarity
    from ernesto_polarity_dev import assess_polarity as experimental_polarity
    from importlib.metadata import version

    baseline_paths=sorted(DIR.glob("*/external_private.json"))
    coverage_paths=sorted(DIR.glob("coverage_posthoc_*.json"))
    if not baseline_paths or not coverage_paths:raise SystemExit("Earlier external and coverage experiments required")
    baseline=baseline_paths[-1].parent
    old=json.loads((baseline/"summary.json").read_text())
    coverage=json.loads(coverage_paths[-1].read_text())
    # Validate frozen core and configuration before any new scoring.
    before=old["manifest"]["hashes"]
    critical=[k for k in before if k.startswith("config/") or k in {
        "ernesto_pipeline.py","ernesto_v06.py","ernesto_polarity.py","ernesto_neural.py",
        "ernesto_hybrid.py","ernesto_hybrid_repair.py","ernesto_structural.py",
        "ernesto_terminology.py","ernesto_morphology.py","ernesto_config.py",
        "ernesto_v02.py","ernesto_v03.py","ernesto_v04.py"}]
    if "ernesto_polarity.py" not in critical or "config/pipeline.json" not in critical:
        raise ValueError("Incomplete frozen manifest")
    for name in critical:
        if not (ROOT/name).is_file() or sha(ROOT/name)!=before[name]:
            raise ValueError("Frozen baseline changed: "+name)
    rows=generate_probe()
    if len(rows)!=100:raise ValueError("Unexpected probe count")
    old_sources={r["source"] for r in generate()}
    # Also check the exact historical development corpus, wherever installed.
    historical=[]
    for p in sorted((ROOT/"research").rglob("*50*.json")):
        try:data=json.loads(p.read_text(encoding="utf8"))
        except (OSError,ValueError):continue
        if isinstance(data,list) and len(data)==50 and all(isinstance(r,dict) and {"source","after","lang","has_error"}.issubset(r) for r in data):
            historical=data
            break
    if not historical:raise ValueError("Original 50-record development dataset not located")
    old_sources.update(r["source"] for r in historical)
    if any(r["source"] in old_sources for r in rows):raise ValueError("Exact source overlap")
    cfg=load_config()
    if cfg["domain"]!="software":raise ValueError("Expected software domain")
    stamp=datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    out=DIR/f"checkpoint_{stamp}"
    out.mkdir(parents=True,mode=0o700)
    save_json(out/"private_probe_inputs.json",rows)
    queue_dir=out/"review_queues";queue_dir.mkdir()
    mapping={}
    for lang in LANGS:
        mapping.update(review_queue(queue_dir/f"{lang}_review.csv",[r for r in rows if r["language"]==lang]))
    save_json(out/"private_blind_mapping.json",mapping)
    candidate_revision=None
    try:
        from huggingface_hub import try_to_load_from_cache
        p=try_to_load_from_cache("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2","config.json")
        if isinstance(p,str) and "snapshots" in Path(p).parts:
            parts=Path(p).parts;candidate_revision=parts[parts.index("snapshots")+1]
    except (ImportError,OSError,ValueError):
        pass
    frozen={
        "decision":"Keep original shipped pipeline unchanged; do not promote experimental polarity or coverage yet.",
        "new_probe_count":len(rows),"new_probe_sources":len({r["source"] for r in rows}),
        "annotation_status":"provisional AI-authored; fresh exact sources but not independent human validation",
        "no_threshold_tuning":True,"shipped_threshold":0.65,
        "previous_calibrated_threshold":old["manifest"]["research_threshold"],
        "frozen_source_hashes":{k:sha(ROOT/k) for k in critical},
        "probe_sha256":sha(out/"private_probe_inputs.json"),
        "model":"sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        "cached_candidate_revision_not_runtime_confirmed":candidate_revision,
        "packages":{k:version(k) for k in ("sentence-transformers","torch","transformers","numpy")},
        "baseline_run":baseline.name,"coverage_report":coverage_paths[-1].name,
        "prior_human_validation_pending":True,
    }
    save_json(out/"FREEZE_MANIFEST.json",frozen)
    print("FROZEN ENGINES; SCORING NEW PROVISIONAL SYNTHETIC PROBE",flush=True)
    results,seconds=score(rows,QualityPipeline(cfg),NeuralSemanticEngine(threshold=0.65),assess_polarity)
    calibrated=frozen["previous_calibrated_threshold"]
    original=summarize(results,calibrated)
    alternate=[]
    for r in results:
        alternate.append(dict(r,polarity=bool(experimental_polarity(r["source"],r["target"],r["language"]))))
    dev=summarize(alternate,calibrated)
    for name,m in [("original fixed",original["overall"]["hybrid_fixed"]),("original prior-calibrated",original["overall"]["hybrid_calibrated"]),("experimental polarity fixed",dev["overall"]["hybrid_fixed"])]:
        print(name,m,flush=True)
    combined={"status":"exploratory checkpoint; independent review pending",
        "new_probe_original":original,"new_probe_experimental_polarity":dev,"new_probe_elapsed_seconds":seconds,
        "coverage_rejected_for_promotion":True,"freeze":frozen}
    save_json(out/"CHECKPOINT_SUMMARY.json",combined)
    save_json(out/"private_probe_predictions.json",results)
    historical_rows=[
        ("Original synthetic fixed",old["challenge"]["overall"]["hybrid_fixed"]),
        ("Original synthetic calibrated",old["challenge"]["overall"]["hybrid_calibrated"]),
        ("Known synthetic + experimental polarity",coverage["synthetic_regression"]["experimental_polarity_fixed"]),
        ("Known synthetic + polarity and coverage",coverage["synthetic_regression"]["experimental_polarity_plus_coverage"]),
        ("External original fixed",old["external"]["summary"]["overall"]["hybrid_fixed"]),
        ("External original calibrated",old["external"]["summary"]["overall"]["hybrid_calibrated"]),
        ("External diagnostic polarity",coverage["external_diagnostic"]["experimental_polarity_fixed"]),
        ("External diagnostic polarity and coverage",coverage["external_diagnostic"]["experimental_polarity_plus_coverage"]),
        ("Fresh probe original fixed",original["overall"]["hybrid_fixed"]),
        ("Fresh probe previous-calibrated",original["overall"]["hybrid_calibrated"]),
        ("Fresh probe experimental polarity fixed",dev["overall"]["hybrid_fixed"])]
    text="""# ERNESTO: Explainable Hybrid Localization Quality Assurance with Human-in-the-Loop Review

Research engineering report — evaluation checkpoint, not a peer-reviewed publication.
Project owner: Enes Çöllüoğlu. AI-assisted engineering, experiment construction and writing.
Review source code and verify bibliographic and authorship requirements before external submission.

## Abstract
ERNESTO investigates deterministic quality checks, lexical polarity cues and cross-lingual semantic similarity as review-candidate signals for software localization. The research compares variants against controlled synthetic contrasts, and separately on a selected expert-labelled English–German WMT2020 MQM subset. Synthetic performance does not transfer reliably to general MT data. An experimental polarity change reduces candidate burden on a known synthetic set, while an exploratory clause-coverage extension introduces additional false positives and does not improve the external subset. We retain the original release and document the failure modes. Human review remains mandatory; independent expert validation of the synthetic corpora is not complete.

## Research framework
The central anchor is Sinitsyna and Savenkov (2024), Comparative Evaluation of Large Language Models for Linguistic Quality Assessment in Machine Translation, AMTA, Volume 2: Presentations, pp. 154–183, https://aclanthology.org/2024.amta-presentations.12/. Their work motivates comparison against human linguistic evaluation. Our rule-plus-embedding approach is not an architectural replication of their LLM pipeline, does not use their private dataset and does not compute DQF-MQM penalties. Freitag et al. (2021) motivate expert MQM annotation; Rei et al. (2020) distinguish MT evaluation metrics from cosine similarity. Savenkov et al. (2021) inform structural markup integrity, Savenkov and Lopez (2022) motivate domain/language disaggregation. WMT26 distinguishes quality scores, error spans and binary error-free assessment. Full source links: ../ACADEMIC_SOURCES.md.

## Method
Details in ../ACADEMIC_PROTOCOL.md and ../ACADEMIC_FINDINGS_V102.md. Prior 50-item synthetic development data are regression evidence only. The primary contrast experiment uses 200 calibration and 300 separate-template challenge records across EN→TR/DE/FR/ES/IT, but only ten template families and 50 distinct English sources. The external sample has 100 clear binary error-positive and 100 error-negative EN→DE WMT2020 translations selected for at least two agreeing expert raters and distinct sources. The external corpus includes grammar, style, terminology and contextual errors beyond ERNESTO's intended coverage. The additional fresh probe has 100 AI-authored contrast records, 10 new English source sentences across five languages, including legitimate locale-format variation, meaning-preserving negative paraphrases and negation-scope contrasts. Exact source separation is verified; this remains a small correlated synthetic study, not independent expert gold. No new threshold tuning. Model cache candidate revision is not runtime-confirmed.

## Results
All methods are compared on binary segment flags; values do not measure category or span correctness. Rows on previously examined cohorts are post-hoc development diagnostics. Fresh-probe results are provisional. No scientific-significance claims.

"""
    text+=table(historical_rows)+"\n\n"
    text+="""## Error analysis and architectural decision
The original external calibrated motor flags only 16/100 erroneous translations with 17/100 false alerts. The candidate flag rate for segments bearing mistranslation annotations was 13/80; for omission 1/9. External error median cosine similarity (.9173) exceeded clean median (.9080), with substantial range overlap. This suggests that cosine thresholds cannot stand in for a broad translation-quality estimator. The experiment does not isolate the causal role of domain. The polarity patch helped previously inspected synthetic records but did not improve the external comparison. Coverage added 3 true positives and 15 false positives on the known synthetic cohort; externally it added 0 true positives and 2 false positives compared with experimental polarity alone. Its omission-specific external accuracy was not assessed. Consequently neither experimental detector is promoted to the shipped pipeline at this checkpoint. Keep them as documented research artifacts and revisit only using a new predeclared evaluation.

## Labour and human agency
Moorkens (2020) and Zwischenberger & Alfer (2022) support investigating labour, autonomy and digital control in translation. The measured false-alert burden is a proxy, not worker time or productivity. The coverage extension's extra false alerts illustrate why adding detectors indiscriminately may be counterproductive. Preserve review evidence, human veto, voluntary compensated expert participation and the prohibition on surveillance or automatic application of unapproved proposals.

## Limitations and next steps
The independent reviewer agreement, final adjudicated labels, fresh naturalistic in-domain benchmark and actual runtime model revision remain pending. The external sample does not represent real prevalence or other target languages; model pretraining overlap is unknown. Reviewers should receive only language-specific queue CSV files and annotation instructions, without the private mapping, synthetic construction, model results or gold. Actual human assessment is not simulated. Keep WMT text and private records local; verify underlying data rights before sharing. No claims of clinical/legal safety, general-purpose quality estimation, production-grade security, or peer review.

## Conclusion
ERNESTO is an explainable software-localization QA research prototype. Evaluation reveals strong controlled structural detection and significant weaknesses in open-domain translation quality assessment. Honest reporting of failed research variants and human oversight is central to the contribution. The deployed engine remains unchanged pending fresh evidence.

""".replace("human veto","human veto")
    with (out/"ACADEMIC_REPORT.md").open("x",encoding="utf8") as f:f.write(text)
    print("CHECKPOINT REPORT:",out/"ACADEMIC_REPORT.md",flush=True)
    print("REVIEW QUEUES:",queue_dir,flush=True)
    print("ACADEMIC ENGINEERING CHECKPOINT COMPLETE; INDEPENDENT HUMAN VALIDATION PENDING.",flush=True)

if __name__=="__main__":
    main()
