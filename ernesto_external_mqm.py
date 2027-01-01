"""External MQM sample. Download only at explicit user request; keep locally."""
import csv
import hashlib
import random
from collections import defaultdict, Counter
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import build_opener, HTTPRedirectHandler
from urllib.parse import urlsplit

URL="https://raw.githubusercontent.com/google/wmt-mqm-human-evaluation/main/newstest2020/ende/mqm_newstest2020_ende.tsv"
MAX_BYTES=100*1024*1024


ALLOWED_URL = (
    "https://raw.githubusercontent.com/google/"
    "wmt-mqm-human-evaluation/main/newstest2020/"
    "ende/mqm_newstest2020_ende.tsv"
)


def validate_download_url(url):
    parsed = urlsplit(url)

    if (
        url != ALLOWED_URL
        or parsed.scheme != "https"
        or parsed.hostname != "raw.githubusercontent.com"
        or parsed.username is not None
        or parsed.password is not None
        or parsed.port not in (None, 443)
    ):
        raise ValueError("Unapproved research download URL")

    return url


class RejectRedirects(HTTPRedirectHandler):
    def redirect_request(
        self, req, fp, code, msg, headers, newurl
    ):
        raise ValueError("Research download redirect blocked")


def secure_open(url, timeout=35):
    validate_download_url(url)
    opener = build_opener(RejectRedirects())
    return opener.open(url, timeout=timeout)


def download(path):
    path=Path(path)
    if path.is_file():
        return path
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=None
    try:
        with secure_open(URL, timeout=35) as response, NamedTemporaryFile(dir=path.parent,delete=False) as out:
            temp=Path(out.name)
            n=0
            while True:
                chunk=response.read(1024*1024)
                if not chunk:break
                n+=len(chunk)
                if n>MAX_BYTES:raise ValueError("Download limit exceeded")
                out.write(chunk)
        temp.replace(path)
    finally:
        if temp is not None and temp.exists():temp.unlink()
    return path

def strip_markup(s):
    return s.replace("<v>","").replace("</v>","")

def read(path, per_class=100, exclude_sources=()):
    csv.field_size_limit(1024*1024)
    # Full translation/system pair, then per-rater decisions.
    pairs={}
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f,delimiter="\t",quoting=csv.QUOTE_NONE)
        common={"system","doc","source","target","rater","category","severity"}
        headers=set(reader.fieldnames or [])

        if {"doc_id","seg_id"}.issubset(headers):
            id_fields=("doc","doc_id","seg_id","system")
        elif "docSegId" in headers:
            id_fields=("doc","docSegId","system")
        else:
            raise ValueError("Unsupported MQM identifier schema")

        required=common.union(id_fields)

        if not required.issubset(headers):
            raise ValueError("Missing MQM columns")
        for r in reader:
            if None in r or any(r.get(k) is None for k in required):
                raise ValueError("Malformed MQM row")
            key=tuple(r[field] for field in id_fields)
            src,tgt=strip_markup(r["source"]),strip_markup(r["target"])
            item=pairs.setdefault(key,dict(source=src,target=tgt,raters=defaultdict(set),valid=True))
            if (src,tgt)!=(item["source"],item["target"]):
                item["valid"]=False
            cat=r["category"].strip().lower()
            sev=r["severity"].strip().lower()
            if not r["rater"]:item["valid"]=False
            # Ignore subjective neutral annotations. Keep major/minor labels.
            if cat in ("no-error","no error","no_error") or sev in ("neutral","no-error","no error"):
                label=False
            elif sev in ("minor","major","critical"):
                label=True
            else:
                item["valid"]=False
                continue
            item["raters"][r["rater"]].add(label)
    pools={False:[],True:[]}
    excluded=0
    for key,item in sorted(pairs.items()):
        votes=[any(v) for v in item["raters"].values()]
        s,t=item["source"],item["target"]
        if (not item["valid"] or len(votes)<2 or len(set(votes))!=1 or
            not s.strip() or not t.strip() or max(len(s),len(t))>5000 or s in exclude_sources):
            excluded+=1
            continue
        label=votes[0]
        sid=hashlib.sha256(repr(key).encode()).hexdigest()[:20]
        pools[label].append(dict(id="WMT20-"+sid,group="WMT20-"+hashlib.sha256(s.encode()).hexdigest()[:20],
            family="WMT20-expert-MQM",split="external",source=s,target=t,language="de",
            category="any_major_minor_error",expected_error=label,domain="unknown",
            annotation_status="external_unanimous_binary",annotator_count=len(votes),
            provenance="WMT2020 expert MQM",document_hash=hashlib.sha256(repr(key[:-2]).encode()).hexdigest()[:20]))
    # One source across both classes; use deterministic shuffled order.
    rng=random.Random(20261231)
    for pool in pools.values():rng.shuffle(pool)
    selected=[]; seen=set(); counts=Counter()
    for label in (False,True):
        for r in pools[label]:
            if counts[label]>=per_class:break
            if r["group"] in seen:continue
            seen.add(r["group"]);selected.append(r);counts[label]+=1
    if not counts[True] or not counts[False]:
        raise ValueError("External sample lacks one binary class; inspect labels")
    return selected,dict(pairs=len(pairs),excluded_pairs=excluded,selected_error=counts[True],
        selected_clean=counts[False],eligible_error=len(pools[True]),eligible_clean=len(pools[False]),
        source_url=URL,source_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),
        population="selected unanimous >=2 raters, at most one variant per English source; class-balanced cap")
