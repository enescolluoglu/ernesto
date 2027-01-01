"""Compare independent binary annotations without exposing gold or model predictions."""
import argparse
import csv
import json
from pathlib import Path

def read_labels(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        r=csv.DictReader(f)
        if not {"id","has_error"}.issubset(r.fieldnames or []):
            raise ValueError("Missing id/has_error columns")
        out={}
        for row in r:
            ident=row["id"]
            if not ident or ident in out:raise ValueError("Missing/duplicate ID")
            v=row["has_error"].strip().lower()
            if v not in ("true","false",""):raise ValueError("Use true, false, or blank")
            out[ident]=None if not v else v=="true"
        return out

def compare(a,b):
    if set(a)!=set(b):raise ValueError("Reviewers must use copies of the same queue")
    valid=[(a[k],b[k]) for k in a if a[k] is not None and b[k] is not None]
    n=len(valid)
    if not n:return dict(total=len(a),paired=0,excluded=len(a),agreement=None,kappa=None)
    obs=sum(x==y for x,y in valid)/n
    pa=sum(x for x,y in valid)/n
    pb=sum(y for x,y in valid)/n
    exp=pa*pb+(1-pa)*(1-pb)
    return dict(total=len(a),paired=n,excluded=len(a)-n,agreement=obs,
                kappa=(obs-exp)/(1-exp) if exp!=1 else None,
                disagreements=[k for k in a if a[k] is not None and b[k] is not None and a[k]!=b[k]])

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("reviewer_a")
    p.add_argument("reviewer_b")
    p.add_argument("--out",required=True)
    a=p.parse_args()
    result=compare(read_labels(a.reviewer_a),read_labels(a.reviewer_b))
    with Path(a.out).open("x",encoding="utf8") as f:json.dump(result,f,indent=2)
    print(json.dumps({k:v for k,v in result.items() if k!="disagreements"},indent=2))
