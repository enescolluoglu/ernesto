"""Evaluate the experimental coverage detector; retain original release unchanged."""
import hashlib
import json
import os
import time
from collections import Counter
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

from ernesto_academic import metrics,predict
from ernesto_coverage_dev import coverage,flag,choose_threshold
from ernesto_polarity_dev import assess_polarity

ROOT=Path(__file__).resolve().parent
DIR=ROOT/"research"/"academic_v10"

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def evaluate(rows,threshold,hybrid_threshold):
    gold=[r["expected_error"] for r in rows]
    old=[predict(r,hybrid_threshold)["hybrid_fixed"] for r in rows]
    newpol=[bool(r["base_detectors"]) or bool(r["neural_flag"]) or r["experimental_polarity"] for r in rows]
    cov=[flag(r["coverage_result"],threshold) for r in rows]
    combined=[a or b for a,b in zip(newpol,cov)]
    return {
        "original_fixed":metrics(gold,old),
        "experimental_polarity_fixed":metrics(gold,newpol),
        "coverage_only_any_error":metrics(gold,cov),
        "experimental_polarity_plus_coverage":metrics(gold,combined),
        "coverage_incremental_TP":sum(g and c and not p for g,c,p in zip(gold,cov,newpol)),
        "coverage_incremental_FP":sum(not g and c and not p for g,c,p in zip(gold,cov,newpol)),
        "eligible_segments":sum(r["coverage_result"]["eligible"] for r in rows),
        "coverage_flagged_segments":sum(cov),
        "omission_subset": {
            "provisional_omission_errors":sum(r["expected_error"] and r["category"]=="omission" for r in rows),
            "omission_detected_by_coverage":sum(r["expected_error"] and r["category"]=="omission" and c for r,c in zip(rows,cov)),
            "omission_detected_by_combined":sum(r["expected_error"] and r["category"]=="omission" and c for r,c in zip(rows,combined)),
        }
    }

def main():
    os.chdir(ROOT)
    os.environ["HF_HUB_OFFLINE"]="1"
    from ernesto_neural import NeuralSemanticEngine
    runs=sorted(DIR.glob("*/external_private.json"))
    if not runs:raise SystemExit("Completed WMT run required")
    run=runs[-1].parent
    cal=json.loads((run/"calibration.json").read_text(encoding="utf8"))["records"]
    challenge=json.loads((run/"challenge.json").read_text(encoding="utf8"))["records"]
    ext=json.loads((run/"external_private.json").read_text(encoding="utf8"))["records"]
    summary=json.loads((run/"summary.json").read_text(encoding="utf8"))
    threshold=summary["manifest"]["research_threshold"]
    if len(cal)!=200 or len(challenge)!=300 or len(ext)!=200:raise ValueError("Unexpected cohort sizes")
    if any(r["split"]!="calibration" for r in cal) or any(r["split"]!="challenge" for r in challenge):
        raise ValueError("Unexpected split")
    neural=NeuralSemanticEngine(threshold=0.65)

    @lru_cache(maxsize=4000)
    def sim(src,tgt):
        return float(neural.assess(src,tgt).similarity)

    def score(rows):
        output=[]
        for i,r in enumerate(rows,1):
            c=coverage(r["source"],r["target"],r["language"],sim)
            pol=bool(assess_polarity(r["source"],r["target"],r["language"]))
            output.append(dict(r,coverage_result=c,experimental_polarity=pol))
            if i%100==0 or i==len(rows):print(f"Coverage: {i}/{len(rows)}",flush=True)
        return output

    t0=time.perf_counter()
    print("CALIBRATION (omission vs clean)",flush=True)
    c=score(cal)
    chosen,sweep=choose_threshold(c,metrics)
    print("Coverage threshold:",chosen if chosen is not None else "disabled",flush=True)
    print("POST-HOC SYNTHETIC REGRESSION",flush=True)
    h=score(challenge)
    print("POST-HOC EXTERNAL DIAGNOSTIC",flush=True)
    e=score(ext)
    result={
        "experiment":"coverage-v103",
        "status":"exploratory_post_hoc",
        "independent_validation":False,
        "engine_changed":False,
        "source_run":run.name,
        "source_hashes":{name:digest(run/name) for name in ("summary.json","calibration.json","challenge.json","external_private.json")},
        "code_sha256":{name:digest(ROOT/name) for name in ("ernesto_coverage_dev.py","ernesto_coverage_research.py","ernesto_polarity_dev.py")},
        "research_similarity_threshold":threshold,
        "coverage_threshold":chosen,
        "threshold_selected_on":"calibration omission vs clean only; post-hoc research",
        "calibration_grid":sweep,
        "synthetic_regression":evaluate(h,chosen,threshold),
        "external_diagnostic":evaluate(e,chosen,threshold),
        "elapsed_seconds":time.perf_counter()-t0,
        "notes":["Coverage is a candidate flag, not confirmed MQM omission or span localization.",
                 "External set has already been examined and cannot support independent claims for this experimental module.",
                 "The external any-error annotations cannot evaluate omission-specific precision.",
                 "Production code and deployed threshold remain untouched."]
    }
    # Keep outputs aggregate-only, no external source text or private labels.
    stamp=datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    out=DIR/f"coverage_posthoc_{stamp}.json"
    with out.open("x",encoding="utf8") as f:json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
    for key in ("synthetic_regression","external_diagnostic"):
        print("\n",key.upper(),flush=True)
        for k,v in result[key].items():print(k,v,flush=True)
    print("\nREPORT:",out,flush=True)
    print("NO PRODUCTION CHANGE. Fresh expert-validated evaluation remains pending.",flush=True)

if __name__=="__main__":
    main()
