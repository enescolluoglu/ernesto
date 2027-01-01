"""ERNESTO 0.9.2: read-only XLIFF 1.2 subset, per trans-unit JSON report."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
from uuid import uuid4
from xml.etree import ElementTree as ET
from ernesto_xml_security import secure_fromstring

NS = "{urn:oasis:names:tc:xliff:document:1.2}"
LANG = "{http://www.w3.org/XML/1998/namespace}lang"
LIMIT = 8*1024*1024


class Builder(ET.TreeBuilder):
    def doctype(self, name, pubid, system):
        raise ValueError("DTD is not accepted")


def content(node):
    text, codes = [], []
    def visit(parent, depth):
        if depth > 32:
            raise ValueError("Inline nesting limit")
        text.append(parent.text or "")
        for child in parent:
            tag = child.tag.removeprefix(NS)
            key = child.get("id","")
            if child.tag not in (NS+"g",NS+"x",NS+"ph") or not key:
                raise NotImplementedError(child.tag)
            codes.append((tag,key))
            if tag == "g":
                visit(child, depth+1)
            elif len(child):
                raise NotImplementedError("nested placeholder")
            else:
                text.append(child.get("equiv-text") or " ")
            text.append(child.tail or "")
    if node is not None:
        visit(node,0)
    return "".join(text), codes


def units(parent, inherited="yes", depth=0):
    if depth > 48:
        raise ValueError("Group nesting limit")
    for child in parent:
        state = child.get("translate", inherited)
        if state not in ("yes","no"):
            raise ValueError("Invalid translate attribute")
        if child.tag == NS+"group":
            yield from units(child,state,depth+1)
        elif child.tag == NS+"trans-unit":
            yield child,state
        elif child.tag == NS+"bin-unit":
            raise ValueError("Binary units are unsupported")


def parse(data, languages):
    if len(data)>LIMIT:
        raise ValueError("Maximum input size: 8 MiB")
    root = secure_fromstring(data)
    if root.tag != NS+"xliff" or root.get("version")!="1.2":
        raise ValueError("Expected namespaced XLIFF 1.2")
    results = []
    for index,file in enumerate(root.findall(NS+"file"),1):
        bodies = file.findall(NS+"body")
        if len(bodies)!=1:
            raise ValueError("Expected one body per file")
        seen = set()
        for unit,state in units(bodies[0]):
            uid = unit.get("id","").strip()
            if not uid or uid in seen:
                raise ValueError(f"Missing or duplicate unit ID in file {index}")
            seen.add(uid)
            row = dict(segment_id=f"{index}:{uid}",unit_id=uid,original=file.get("original"),
                       issues=[],status="locked" if state=="no" else "pending")
            results.append(row)
            if state=="no":
                continue
            sources, targets = unit.findall(NS+"source"),unit.findall(NS+"target")
            if len(sources)!=1 or len(targets)>1:
                raise ValueError("Invalid source/target count: "+row["segment_id"])
            src = sources[0]
            tgt = targets[0] if targets else None
            sl = src.get(LANG) or file.get("source-language","")
            tl = (tgt.get(LANG) if tgt is not None else None) or file.get("target-language","")
            lang = tl.lower().split("-")[0]
            row.update(source_locale=sl,target_locale=tl,language=lang)
            if unit.find(NS+"seg-source") is not None:
                row["status"]="unsupported_segmentation"
                continue
            try:
                source, left = content(src)
                target, right = content(tgt)
            except NotImplementedError as exc:
                row.update(status="unsupported_inline",detail=str(exc))
                continue
            row.update(source=source,target=target,source_codes=left,target_codes=right)
            if not target.strip() and not right:
                row["status"]="missing_target"
            elif sl.lower().split("-")[0]!="en" or lang not in languages:
                row["status"]="unsupported_language"
            elif max(len(source),len(target))>5000:
                row["status"]="over_length"
            elif not source.strip() or not target.strip():
                row["status"]="manual_review"
            if Counter(left)!=Counter(right) and row["status"]!="missing_target":
                row["issues"].append(dict(detector="xliff_inline",original_signal="Inline type/ID mismatch",
                                          review_required=True))
    if not results:
        raise ValueError("No trans-units found")
    return results


def analyze(rows,engine):
    for row in rows:
        if row["status"]=="pending":
            findings = engine.assess(row["segment_id"],row["source"],row["target"],row["language"])
            row["issues"].extend(f.to_dict() for f in findings)
            row["status"]="review_required" if row["issues"] else "no_flags"
    return dict(version="0.9.2-dev",segments=len(rows),confirmed_errors=None,
                counts=dict(Counter(r["status"] for r in rows)),results=rows)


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
    folder=Path("exports")/("xliff12_"+uuid4().hex[:12])
    folder.mkdir(mode=0o700,parents=True)
    out=folder/"report.json"
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    print("Segments:",len(rows),report["counts"])
    print("Report:",out.resolve())


if __name__=="__main__":
    main()
