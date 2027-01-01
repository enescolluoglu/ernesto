"""ERNESTO CSV 0.9.1. Local, English-source QA, no automatic edits."""
import argparse
import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

HEADER = ["segment_id", "source", "target", "language"]
FIELDS = HEADER + ["status", "candidate_count", "detectors"]
SAMPLE = [
    ["TR-1","Your subscription will not be renewed automatically.","Aboneliğiniz otomatik olarak yenilenmeyecektir.","tr"],
    ["TR-2","Your subscription will not be renewed automatically.","Aboneliğiniz otomatik olarak yenilenecektir.","tr"],
    ["DE-1","You have 15 days remaining.","Sie haben noch 30 Tage.","de"],
    ["FR-1","Welcome, {username}!","Bienvenue !","fr"],
    ["ES-1","Your payment was successful.","Your payment was successful.","es"],
    ["IT-1","Your account has been deleted.","Il tuo account è stato eliminato.","it"],
    ["TR-3","Save changes.","","tr"],
]


def read_csv(path, languages):
    rows, seen = [], set()
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        first = f.readline()
        sep = ";" if first.count(";") > first.count(",") else ","
        f.seek(0)
        reader = csv.reader(f, delimiter=sep, strict=True)
        header = next(reader, [])
        if sorted(header) != sorted(HEADER):
            raise ValueError("Required columns: " + ", ".join(HEADER))
        for cells in reader:
            if not cells:
                continue
            line = reader.line_num
            if len(cells) != 4 or any("\0" in x for x in cells):
                raise ValueError(f"Invalid row ending at line {line}")
            d = dict(zip(header, cells))
            sid = d["segment_id"] = d["segment_id"].strip()
            d["language"] = d["language"].strip().lower()
            if not sid or len(sid)>128 or sid in seen:
                raise ValueError(f"Missing, long or duplicate ID at line {line}")
            if d["language"] not in languages:
                raise ValueError(f"Unsupported language at line {line}")
            if not d["source"].strip() or max(len(d["source"]),len(d["target"]))>5000:
                raise ValueError(f"Empty source or text over 5000 characters at line {line}")
            seen.add(sid)
            rows.append(d)
    if not rows:
        raise ValueError("No segments")
    return rows


def analyze(rows, engine):
    results = []
    for d in rows:
        issues = []
        status = "missing_target"
        if d["target"].strip():
            issues = [issue.to_dict() for issue in engine.assess(**d)]
            status = "review_required" if issues else "no_flags"
        results.append(dict(d, status=status, issues=issues))
    return results


def display(value):
    text = str(value)
    if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t","\r","\n")):
        return "'" + text
    return text


def export(results, root):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    folder = Path(root) / ("csv_" + stamp + "_" + uuid4().hex[:8])
    folder.mkdir(parents=True, mode=0o700)
    counts = {s:sum(r["status"]==s for r in results)
              for s in ("no_flags","review_required","missing_target")}
    report = dict(version="0.9.1-dev", segments=len(results), counts=counts,
                  confirmed_errors=None, results=results)
    (folder/"report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),encoding="utf8")
    with (folder/"review.csv").open("x",encoding="utf-8-sig",newline="") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL)
        writer.writerow(FIELDS)
        for r in results:
            writer.writerow([display(r[k]) for k in HEADER]+[r["status"],len(r["issues"]),
                             "|".join(i["detector"] for i in r["issues"])])
    return folder, counts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    source = args.input.resolve()
    os.chdir(Path(__file__).resolve().parent)
    os.environ["HF_HUB_OFFLINE"] = "1"
    from ernesto_config import load_config
    config = load_config()
    try:
        rows = read_csv(source, config["supported_languages"])
    except (OSError, ValueError, csv.Error) as e:
        parser.error(str(e))
    from ernesto_hybrid import HybridPipeline
    results = analyze(rows, HybridPipeline(config))
    folder, counts = export(results, "exports")
    for r in results:
        print(r["segment_id"], r["status"], [x["detector"] for x in r["issues"]])
    print("Segments:", len(rows), counts)
    print("Reports:", folder.resolve())


if __name__ == "__main__":
    main()
