"""ERNESTO research runner: synthetic challenge and optional external MQM."""
import argparse
import csv
import hashlib
import json
import math
import os
import platform
import sys
import time
from collections import defaultdict,Counter
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path

from ernesto_research_corpus import generate
from ernesto_external_mqm import read as read_mqm, download as download_mqm
from ernesto_repair_research import evaluate as evaluate_repairs

ROOT=Path(__file__).resolve().parent
DIR=ROOT/"research"/"academic_v10"
THRESHOLDS=[round(i/100,2) for i in range(35,91,5)]+[0.65]
THRESHOLDS=sorted(set(THRESHOLDS))
FIXED=0.65


def ratio(n,d):
    return n/d if d else None


def metrics(gold,pred):
    if len(gold)!=len(pred):raise ValueError("Length mismatch")
    tp=sum(a and b for a,b in zip(gold,pred))
    tn=sum(not a and not b for a,b in zip(gold,pred))
    fp=sum(not a and b for a,b in zip(gold,pred))
    fn=sum(a and not b for a,b in zip(gold,pred))
    return dict(n=len(gold),TP=tp,TN=tn,FP=fp,FN=fn,
                precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),
                f1=ratio(2*tp,2*tp+fp+fn),accuracy=ratio(tp+tn,len(gold)),
                false_alerts_per_100_clean=ratio(100*fp,fp+tn),
                alerts_per_100_segments=ratio(100*(tp+fp),len(gold)))


def predict(r,threshold):
    return {"always_clean":False,"deterministic":bool(r["base_detectors"]),
            "polarity_only":r["polarity"],"deterministic_polarity":bool(r["base_detectors"]) or r["polarity"],
            "neural_fixed":r["neural_flag"],
            "hybrid_fixed":bool(r["base_detectors"]) or r["polarity"] or r["neural_flag"],
            "neural_calibrated":r["similarity"]<threshold,
            "hybrid_calibrated":bool(r["base_detectors"]) or r["polarity"] or r["similarity"]<threshold}


def calibrate(rows):
    # Maximize hybrid F1; ties prefer precision then lower threshold (fewer alerts).
    if not rows or any(r["split"]!="calibration" for r in rows):
        raise ValueError("Only calibration records may tune the threshold")
    scores=[]
    for t in THRESHOLDS:
        m=metrics([r["expected_error"] for r in rows],[predict(r,t)["hybrid_calibrated"] for r in rows])
        scores.append(dict(threshold=t,**m))
    best=max(scores,key=lambda m:(m["f1"] or 0,m["precision"] or 0,-m["threshold"]))
    return best["threshold"],scores


def summarize(rows,threshold):
    if not rows:return {}
    variants=list(predict(rows[0],threshold))
    def table(rs):
        gold=[r["expected_error"] for r in rs]
        return {v:metrics(gold,[predict(r,threshold)[v] for r in rs]) for v in variants}
    groups=defaultdict(list)
    for r in rows:
        groups[(r["language"],r["category"])].append(r)
    return dict(overall=table(rows),
        by_language={lang:table([r for r in rows if r["language"]==lang]) for lang in sorted({r["language"] for r in rows})},
        by_category={cat:table([r for r in rows if r["category"]==cat]) for cat in sorted({r["category"] for r in rows})},
        by_language_category={f"{l}/{c}":table(rs) for (l,c),rs in groups.items()})


def score(rows,base,neural,polarity):
    output=[]
    start=time.perf_counter()
    for i,r in enumerate(rows,1):
        s,t,l=r["source"],r["target"],r["language"]
        findings=base.assess(r["id"],s,t,l)
        polarity_hits=polarity(s,t,l)
        result=neural.assess(s,t)
        similarity=float(result.similarity)
        if not math.isfinite(similarity):raise ValueError("Nonfinite similarity")
        if abs(float(result.threshold)-FIXED)>1e-8:
            raise ValueError("Unexpected frozen threshold")
        output.append(dict(r,base_detectors=[f.detector for f in findings],
            base_findings=[f.to_dict() for f in findings],
            polarity=bool(polarity_hits),polarity_evidence=[h.evidence for h in polarity_hits],
            similarity=similarity,neural_flag=bool(result.review_required)))
        if i%100==0 or i==len(rows):
            print(f"Scored {i}/{len(rows)}",flush=True)
    return output,time.perf_counter()-start


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x",encoding="utf8") as f:
        json.dump(value,f,ensure_ascii=False,indent=2,allow_nan=False)


def review_queue(path,rows):
    # Blind provisional review: expected labels and model output are excluded.
    import random
    import uuid
    mapping={}
    rows=list(rows)
    random.Random(20261231).shuffle(rows)
    with path.open("x",newline="",encoding="utf-8-sig") as f:
        w=csv.writer(f)
        w.writerow(["id","language","source","target","domain","has_error","category","severity","reason"])
        for r in rows:
            blind_id=uuid.uuid4().hex
            mapping[blind_id]=r["id"]
            w.writerow([blind_id,r["language"],r["source"],r["target"],r["domain"],"","","",""])
    return mapping


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--with-external",action="store_true",help="Download public WMT2020 MQM (roughly 41 MB) if absent")
    args=parser.parse_args()
    os.chdir(ROOT)
    os.environ["HF_HUB_OFFLINE"]="1"
    from ernesto_config import load_config
    from ernesto_pipeline import QualityPipeline
    from ernesto_neural import NeuralSemanticEngine
    from ernesto_polarity import assess_polarity
    from ernesto_hybrid import HybridPipeline
    from ernesto_hybrid_repair import HybridRepairEngine
    from importlib.metadata import version
    rows=generate()
    candidates=sorted((ROOT/"research").rglob("evaluation_v06_50.json"))
    # Prefer the actual dataset (not the result report). Validate schema.
    previous=None
    for path in candidates:
        obj=json.loads(path.read_text(encoding="utf8"))
        if isinstance(obj,list) and len(obj)==50 and all(isinstance(r,dict) and "source" in r for r in obj):
            previous=obj
            break
    if previous is None:
        for path in sorted((ROOT/"research").rglob("*50*.json")):
            obj=json.loads(path.read_text(encoding="utf8"))
            if isinstance(obj,list) and len(obj)==50 and all(isinstance(r,dict) and {"source","after","lang","has_error"}.issubset(r) for r in obj):
                previous=obj
                break
    if previous is None:
        raise ValueError("Original 50-record development dataset not found under research; locate it before running")
    old_sources={r["source"] for r in previous}
    old_sources.add("Your subscription will not be renewed automatically.")
    if any(r["source"] in old_sources for r in rows):
        raise ValueError("Challenge source overlaps known development set")
    cal=[r for r in rows if r["split"]=="calibration"]
    challenge=[r for r in rows if r["split"]=="challenge"]
    if not (not {r['family'] for r in cal} & {r['family'] for r in challenge}):
        raise AssertionError('Validation failed: ernesto_academic.py:164')
    if not (not {r['source'] for r in cal} & {r['source'] for r in challenge}):
        raise AssertionError('Validation failed: ernesto_academic.py:165')
    stamp=datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    out=DIR/stamp
    out.mkdir(parents=True,mode=0o700)
    save_json(out/"synthetic_inputs.json",rows)
    save_json(out/"private_blind_mapping.json",review_queue(out/"blind_annotation_queue.csv",challenge))
    cfg=load_config()
    if cfg["domain"]!="software":
        raise ValueError("Expected frozen software configuration for synthetic experiment")
    if not set(r["language"] for r in rows).issubset(cfg["supported_languages"]):
        raise ValueError("Missing target language")
    base=QualityPipeline(cfg)
    neural=NeuralSemanticEngine(threshold=FIXED)
    print("\nCALIBRATION: synthetic provisional labels",flush=True)
    c,ct=score(cal,base,neural,assess_polarity)
    chosen,sweep=calibrate(c)
    save_json(out/"calibration.json",dict(threshold=chosen,grid=sweep,records=c,elapsed_seconds=ct))
    print("Frozen selected threshold:",chosen,flush=True)
    print("\nCHALLENGE: separate template families, provisional labels",flush=True)
    h,ht=score(challenge,base,neural,assess_polarity)
    summary=summarize(h,chosen)
    for variant,metric in summary["overall"].items():
        print(variant,metric,flush=True)
    for r in h:
        r["predictions"]=predict(r,chosen)
    save_json(out/"challenge.json",dict(summary=summary,elapsed_seconds=ht,records=h,
            independent_human_validation=False))
    repairs=evaluate_repairs(HybridRepairEngine(HybridPipeline(cfg,neural_engine=neural)))
    save_json(out/"repair.json",repairs)
    print("\nREPAIR", {k:v for k,v in repairs.items() if k!="records"},flush=True)
    external=dict(status="not_requested")
    if args.with_external:
        try:
            raw=download_mqm(DIR/"private_external"/"mqm_newstest2020_ende.tsv")
            ext,metadata=read_mqm(raw,exclude_sources=old_sources|{r["source"] for r in rows})
            # Separate domain-aware run; do not compare numerically to software challenge.
            other=deepcopy(cfg);other["domain"]="unknown"
            scored,seconds=score(ext,QualityPipeline(other),neural,assess_polarity)
            external=dict(status="completed",metadata=metadata,
                          summary=summarize(scored,chosen),elapsed_seconds=seconds)
            # Retain data locally, never package it into distributable files.
            save_json(out/"external_private.json",dict(external,records=scored))
            print("\nEXTERNAL MQM",external["summary"]["overall"],flush=True)
        except (OSError,ValueError,KeyError,csv.Error,TimeoutError) as exc:
            external=dict(status="pending",reason=str(exc))
            print("\nEXTERNAL MQM PENDING:",exc,flush=True)
    modules=sorted(str(f.relative_to(ROOT)) for f in list(ROOT.glob("ernesto_*.py"))+list((ROOT/"config").rglob("*")) if f.is_file())
    manifest=dict(project="ERNESTO",experiment="academic-v10",timestamp=stamp,
        python=sys.version,platform=platform.platform(),packages={p:version(p) for p in
           ["sentence-transformers","torch","transformers","numpy"]},
        model="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        model_revision="not recorded automatically; resolve before final publication",
        shipped_threshold=FIXED,research_threshold=chosen,configuration_changed=False,
        source_families=10,calibration_records=len(cal),challenge_records=len(challenge),
        hashes={m:digest(ROOT/m) for m in modules if (ROOT/m).is_file()},
        synthetic_sha256=digest(out/"synthetic_inputs.json"),
        external_status=external["status"],challenge_independent_human_validation=False)
    save_json(out/"manifest.json",manifest)
    combined=dict(manifest=manifest,challenge=summary,external=external,
        repair={k:v for k,v in repairs.items() if k!="records"})
    save_json(out/"summary.json",combined)
    from ernesto_research_report import write_report
    write_report(out/"RESULTS.md",combined)
    print("\nRESEARCH RUN COMPLETED:",out,flush=True)
    print("Independent expert review of the synthetic suite is still pending.",flush=True)


if __name__=="__main__":
    main()
