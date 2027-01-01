"""ERNESTO 0.9.4: read-only TMX 1.4 plain-text QA."""
import argparse
import json
import os
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from uuid import uuid4
from xml.etree import ElementTree as ET
from ernesto_xml_security import secure_fromstring
from ernesto_xliff12 import Builder, LIMIT

LANG = "{http://www.w3.org/XML/1998/namespace}lang"


def locale(code):
    return code.strip().lower()


def parse(data, languages):
    if len(data) > LIMIT:
        raise ValueError("Input exceeds 8 MiB")
    root = secure_fromstring(data)
    if root.tag != "tmx" or root.get("version") != "1.4":
        raise ValueError("Expected unnamespaced TMX version 1.4")
    headers, bodies = root.findall("header"), root.findall("body")
    if len(headers) != 1 or len(bodies) != 1:
        raise ValueError("Expected one header and one body")
    default = locale(headers[0].get("srclang", ""))
    if not default:
        raise ValueError("Missing header srclang")
    rows = []
    units = bodies[0].findall("tu")
    if not units:
        raise ValueError("No translation units")
    for index, u in enumerate(units, 1):
        variants = {}
        for v in u.findall("tuv"):
            code = locale(v.get(LANG, ""))
            segments = v.findall("seg")
            if not code or code in variants or len(segments) != 1:
                raise ValueError(f"Invalid or duplicate variant in unit {index}")
            variants[code] = segments[0]
        sl = locale(u.get("srclang", default))
        if sl == "*all*":
            english = [c for c in variants if c.split("-")[0] == "en"]
            sl = english[0] if len(english) == 1 else ""
        base = dict(unit_id=u.get("tuid"), unit_position=index, source_locale=sl)
        if not sl or sl not in variants or sl.split("-")[0] != "en":
            rows.append(dict(base, segment_id=f"{index}:0", status="unsupported_source", issues=[]))
            continue
        src = variants[sl]
        targets = [(c, s) for c, s in variants.items() if c != sl]
        if not targets:
            rows.append(dict(base, segment_id=f"{index}:0", status="missing_target", issues=[],
                             source=(src.text or "") if not len(src) else None))
            continue
        for i, (tl, tgt) in enumerate(targets, 1):
            row = dict(base, segment_id=f"{index}:{i}", target_locale=tl,
                       language=tl.split("-")[0], issues=[], status="pending")
            rows.append(row)
            if len(src) or len(tgt):
                row["status"] = "unsupported_inline"
                continue
            source, target = src.text or "", tgt.text or ""
            row.update(source=source, target=target)
            if not source.strip():
                row["status"] = "manual_review"
            elif not target.strip():
                row["status"] = "missing_target"
            elif row["language"] not in languages:
                row["status"] = "unsupported_language"
            elif max(len(source),len(target)) > 5000:
                row["status"] = "over_length"
    return rows


def consistency(rows):
    groups = defaultdict(list)
    for row in rows:
        if row["status"] in ("no_flags", "review_required"):
            key = (row["source_locale"], row["target_locale"],
                   unicodedata.normalize("NFC", row["source"]))
            groups[key].append(row)
    conflicts, duplicate_groups = [], 0
    for (sl, tl, source), group in groups.items():
        if len(group) < 2:
            continue
        variants = defaultdict(list)
        for r in group:
            variants[unicodedata.normalize("NFC",r["target"])].append(r["segment_id"])
        if any(len(ids)>1 for ids in variants.values()):
            duplicate_groups += 1
        if len(variants) < 2:
            continue
        gid = f"TM-CONFLICT-{len(conflicts)+1:04d}"
        conflicts.append(dict(group_id=gid, source_locale=sl, target_locale=tl,
            source=source, variants=[dict(target=t,segment_ids=ids) for t,ids in variants.items()],
            review_required=True))
        for row in group:
            row["issues"].append(dict(detector="tmx_consistency",
                original_signal="Multiple translations for identical source",
                group_id=gid, review_required=True))
            row["status"] = "review_required"
    return conflicts, duplicate_groups


def analyze(rows, engine):
    for row in rows:
        if row["status"] == "pending":
            findings = engine.assess(row["segment_id"],row["source"],row["target"],row["language"])
            row["issues"].extend(f.to_dict() for f in findings)
            row["status"] = "review_required" if row["issues"] else "no_flags"
    conflicts, duplicates = consistency(rows)
    return dict(version="0.9.4-dev", format="TMX 1.4", records=len(rows),
                confirmed_errors=None, counts=dict(Counter(r["status"] for r in rows)),
                consistency_candidates=conflicts, duplicate_groups=duplicates, results=rows)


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
        with path.open("rb") as f:
            rows=parse(f.read(LIMIT+1),config["supported_languages"])
    except (OSError,ValueError,ET.ParseError,LookupError) as exc:
        cli.error(str(exc))
    from ernesto_hybrid import HybridPipeline
    report=analyze(rows,HybridPipeline(config))
    out=Path("exports")/("tmx_"+uuid4().hex[:12])/"report.json"
    out.parent.mkdir(mode=0o700,parents=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    print("Records:",len(rows),report["counts"])
    print("Consistency candidate groups:",len(report["consistency_candidates"]))
    print("Duplicate groups:",report["duplicate_groups"])
    print("Report:",out.resolve())


if __name__=="__main__":
    main()
