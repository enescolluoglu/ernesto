"""Unified file analysis; no input writeback."""
import argparse
import csv
import json
import os
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from xml.etree.ElementTree import ParseError

from ernesto_csv import read_csv
from ernesto_xliff12 import parse as xliff12, LIMIT
from ernesto_xliff20 import parse as xliff20
from ernesto_tmx import parse as tmx, consistency
from ernesto_jsonpo import parse_json, parse_po
from ernesto_tbx import parse as tbx, GlossaryPipeline

FORMATS=("csv","xliff12","xliff20","tmx","json","po")


def prepare(kind,data,languages,language=None,source=None,glossary=None,max_rows=5000):
    if kind not in FORMATS:
        raise ValueError("Unsupported format")
    if len(data)>LIMIT or (source is not None and len(source)>LIMIT):
        raise ValueError("Input size limit")
    if kind in ("json","po"):
        if language not in languages:
            raise ValueError("Select a supported target language")
    elif language is not None:
        raise ValueError("Language is taken from the file")
    if (kind=="json") != (source is not None):
        raise ValueError("JSON requires a separate English source; other formats do not")
    if kind=="csv":
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"input.csv"
            path.write_bytes(data)
            rows=[dict(r,status="pending" if r["target"].strip() else "missing_target",issues=[])
                  for r in read_csv(path,languages)]
    elif kind=="json":
        rows=parse_json(source,data,language)
    elif kind=="po":
        rows=parse_po(data,language)
    else:
        rows={"xliff12":xliff12,"xliff20":xliff20,"tmx":tmx}[kind](data,languages)
    if not rows or len(rows)>max_rows:
        raise ValueError(f"Expected between 1 and {max_rows} records")
    terms=tbx(glossary) if glossary is not None else None
    return rows,terms


def analyze(kind,prepared,pipeline,domain):
    rows,terms=prepared
    if terms is not None:
        pipeline=GlossaryPipeline(pipeline,terms,domain)
    for row in rows:
        if row["status"]=="pending":
            for finding in pipeline.assess(row["segment_id"],row["source"],row["target"],row["language"]):
                row["issues"].append(finding.to_dict())
            row["status"]="review_required" if row["issues"] else "no_flags"
    groups,duplicates=consistency(rows) if kind=="tmx" else ([],0)
    return dict(project="ERNESTO",version="0.9.7-dev",format=kind,domain=domain,
                records=len(rows),counts=dict(Counter(r["status"] for r in rows)),
                confirmed_errors=None,glossary_mappings=len(terms or {}),
                consistency_candidates=groups,duplicate_groups=duplicates,results=rows)


def review_report(report):
    """Adapt file-level candidates to the existing finding schema."""
    from ernesto_issue_manager import enrich_report
    issues=[]
    for row in report["results"]:
        raw=list(row["issues"])
        if row["status"] in ("missing_target","extra_target","fuzzy_review"):
            raw.append(dict(detector="file_validation",original_signal=row["status"],
                            category="Accuracy",subcategory="Unspecified"))
        for hit in raw:
            defaults=dict(segment_id=row["segment_id"],source=row.get("source") or "",
                target=row.get("target") or "",language=row.get("language") or "unknown",
                domain=report["domain"],category="Unmapped",subcategory="Unspecified",
                evidence=hit.get("original_signal","File review required"),
                risk="unassigned",severity=None,review_required=True,status="candidate")
            issues.append(dict(defaults,**hit))
    return enrich_report(dict(report,issues=issues,issue_candidates=len(issues)))


def read(path):
    if path is None:
        return None
    with Path(path).open("rb") as f:
        value=f.read(LIMIT+1)
    if len(value)>LIMIT:
        raise ValueError("Input exceeds 8 MiB")
    return value


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("format",choices=FORMATS)
    cli.add_argument("file",type=Path)
    cli.add_argument("--source",type=Path)
    cli.add_argument("--language")
    cli.add_argument("--tbx",type=Path)
    args=cli.parse_args()
    try:
        data,source,glossary=read(args.file),read(args.source),read(args.tbx)
        os.chdir(Path(__file__).resolve().parent)
        os.environ["HF_HUB_OFFLINE"]="1"
        from ernesto_config import load_config
        cfg=load_config()
        prepared=prepare(args.format,data,cfg["supported_languages"],args.language,source,glossary)
    except (OSError,ValueError,csv.Error,RecursionError,ParseError,LookupError) as exc:
        cli.error(str(exc))
    from ernesto_hybrid import HybridPipeline
    report=analyze(args.format,prepared,HybridPipeline(cfg),cfg["domain"])
    out=Path("exports")/("file_"+uuid4().hex[:12])/"report.json"
    out.parent.mkdir(parents=True,mode=0o700)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    print(args.format,report["counts"],"Glossary:",report["glossary_mappings"])
    print("Report:",out.resolve())


if __name__=="__main__":
    main()
