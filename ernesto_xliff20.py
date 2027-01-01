"""ERNESTO 0.9.3: read-only XLIFF 2.0 subset for local QA."""
import argparse
import json
import os
from collections import Counter
from pathlib import Path
from uuid import uuid4
from xml.etree import ElementTree as ET
from ernesto_xml_security import secure_fromstring
from ernesto_xliff12 import Builder, LIMIT, analyze as run_qa

N = "{urn:oasis:names:tc:xliff:document:2.0}"


def blocks(parent, inherited="yes", depth=0):
    if depth > 48:
        raise ValueError("Group nesting limit")
    for node in parent:
        state = node.get("translate", inherited)
        if node.tag == N+"group":
            yield from blocks(node, state, depth+1)
        elif node.tag == N+"unit":
            yield node, state


def content(node):
    parts, codes = [], []
    def visit(n, depth):
        if depth > 32:
            raise ValueError("Inline nesting limit")
        parts.append(n.text or "")
        for c in n:
            code = c.get("id")
            if c.tag not in (N+"pc", N+"ph") or not code or c.get("copyOf"):
                raise NotImplementedError(c.tag)
            codes.append((c.tag[len(N):],code))
            if c.tag == N+"pc":
                visit(c,depth+1)
            elif len(c) or c.text:
                raise NotImplementedError("non-empty ph")
            else:
                parts.append(c.get("equiv") or " ")
            parts.append(c.tail or "")
    if node is not None:
        visit(node,0)
    return "".join(parts), codes


def unique(node, seen):
    value = node.get("id","").strip()
    if not value or value in seen:
        raise ValueError("Missing or duplicate ID: "+node.tag)
    seen.add(value)
    return value


def parse(data, languages):
    if len(data)>LIMIT:
        raise ValueError("Input exceeds 8 MiB")
    root = secure_fromstring(data)
    if root.tag != N+"xliff" or root.get("version") != "2.0":
        raise ValueError("Expected XLIFF 2.0 namespace and version")
    sl,tl = root.get("srcLang",""),root.get("trgLang","")
    lang = tl.lower().split("-")[0]
    rows, files = [], set()
    for fi,f in enumerate(root.findall(N+"file"),1):
        fid = unique(f, files)
        units=set()
        for ui,(u,state) in enumerate(blocks(f,f.get("translate","yes")),1):
            uid = unique(u,units)
            ids=set()
            segments=u.findall(N+"segment")
            if not segments:
                raise ValueError("No segment in unit "+uid)
            for pos,s in enumerate(segments,1):
                sid = unique(s,ids) if "id" in s.attrib else None
                row=dict(segment_id=f"{fi}:{ui}:{pos}",file_id=fid,unit_id=uid,
                         original=f.get("original"),xliff_segment_id=sid,
                         segment_position=pos,source_locale=sl,target_locale=tl,
                         language=lang,state=s.get("state","initial"),issues=[],status="pending")
                rows.append(row)
                if state=="no":
                    row["status"]="locked"
                    continue
                if state!="yes":
                    raise ValueError("Unexpected translate attribute")
                a,b = s.findall(N+"source"),s.findall(N+"target")
                if len(a)!=1 or len(b)>1:
                    raise ValueError("Invalid source/target count in "+uid)
                try:
                    src,left=content(a[0])
                    tgt,right=content(b[0] if b else None)
                except NotImplementedError as exc:
                    row.update(status="unsupported_inline",detail=str(exc))
                    continue
                row.update(source=src,target=tgt,source_codes=left,target_codes=right)
                if not tgt.strip() and not right:
                    row["status"]="missing_target"
                elif sl.lower().split("-")[0]!="en" or lang not in languages:
                    row["status"]="unsupported_language"
                elif max(len(src),len(tgt))>5000:
                    row["status"]="over_length"
                elif not src.strip() or not tgt.strip():
                    row["status"]="manual_review"
                if Counter(left)!=Counter(right) and row["status"]!="missing_target":
                    row["issues"].append(dict(detector="xliff_inline",original_signal="Inline type/ID mismatch",review_required=True))
    if not rows:
        raise ValueError("No segments")
    return rows


def analyze(rows,engine):
    report=run_qa(rows,engine)
    report.update(version="0.9.3-dev",format="XLIFF 2.0")
    return report


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("input",type=Path)
    args=cli.parse_args()
    path=args.input.resolve()
    os.chdir(Path(__file__).resolve().parent)
    os.environ["HF_HUB_OFFLINE"]="1"
    from ernesto_config import load_config
    config=load_config()
    try:
        with path.open("rb") as stream:
            rows=parse(stream.read(LIMIT+1),config["supported_languages"])
    except (OSError,ValueError,ET.ParseError,LookupError) as exc:
        cli.error(str(exc))
    from ernesto_hybrid import HybridPipeline
    report=analyze(rows,HybridPipeline(config))
    out=Path("exports")/("xliff20_"+uuid4().hex[:12])/"report.json"
    out.parent.mkdir(mode=0o700,parents=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    for r in rows:
        print(r["unit_id"],r["xliff_segment_id"] or r["segment_position"],r["status"],[i["detector"] for i in r["issues"]])
    print("Segments:",len(rows),report["counts"])
    print("Report:",out.resolve())


if __name__=="__main__":
    main()
