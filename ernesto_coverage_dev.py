"""Research-only clause coverage heuristic; no claim of omission localisation."""
import math
import re

COORDINATORS={
    "en":("and","but"),
    "tr":("ve","ama","ancak"),
    "de":("und","aber"),
    "fr":("et","mais"),
    "es":("y","pero"),
    "it":("e","ma"),
}
WORD=re.compile(r"[^\W\d_]+",re.UNICODE)
GRID=(None,0.35,0.40,0.45,0.50,0.55,0.60,0.65,0.70,0.75)

def split_units(text,language):
    markers=COORDINATORS[language]
    pattern=r"\s+(?:"+ "|".join(map(re.escape,markers))+r")\s+|\s*;\s*"
    return [p.strip() for p in re.split(pattern,text,flags=re.IGNORECASE) if p.strip()]

def source_units(text):
    units=split_units(text,"en")
    # Abstain on short coordinates, list-like fragments, and long chains.
    if not 2<=len(units)<=4 or any(len(WORD.findall(t))<3 for t in units):
        return []
    return units

def target_units(text,language):
    parts=split_units(text,language)
    if 2<=len(parts)<=4 and all(len(WORD.findall(t))>=2 for t in parts):
        return list(dict.fromkeys([text]+parts))
    return [text]

def coverage(source,target,language,similarity):
    if language not in COORDINATORS or language=="en":
        raise ValueError("Unsupported target language")
    parts=source_units(source)
    if not parts or not target.strip():
        return {"eligible":False,"coverage":None,"source_units":len(parts),"target_units":0}
    targets=target_units(target,language)
    best=[]
    for src in parts:
        values=[float(similarity(src,tgt)) for tgt in targets]
        if any(not math.isfinite(v) or not -1.0001<=v<=1.0001 for v in values):
            raise ValueError("Invalid semantic similarity")
        best.append(max(values))
    return {"eligible":True,"coverage":min(best),"source_units":len(parts),"target_units":len(targets)}

def flag(result,threshold):
    return threshold is not None and result["eligible"] and result["coverage"]<threshold

def choose_threshold(rows,metric):
    if not rows or any(r["split"]!="calibration" for r in rows):
        raise ValueError("Calibration only")
    # Omission-labelled corrupted rows versus all clean rows. Other error types
    # are not negatives for omission truth; exclude them from threshold selection.
    cohort=[r for r in rows if not r["expected_error"] or r["category"]=="omission"]
    if not any(r["expected_error"] for r in cohort) or not any(not r["expected_error"] for r in cohort):
        raise ValueError("Both omission and clean labels required")
    gold=[r["expected_error"] for r in cohort]
    scores=[]
    for t in GRID:
        m=metric(gold,[flag(r["coverage_result"],t) for r in cohort])
        scores.append(dict(threshold=t,**m))
    # Prefer disabled when no detection improvement is supported.
    selected=max(scores,key=lambda m:(m["f1"] or 0,m["precision"] or 0,-(m["threshold"] if m["threshold"] is not None else -1)))
    return selected["threshold"],scores
