"""Run from the ERNESTO root with the isolated CI interpreter."""
import collections
import json
from pathlib import Path
import re
import subprocess
import sys

def run(*args, capture=False):
    return subprocess.run([sys.executable, "-I", "-m", *args],
                          stdout=subprocess.PIPE if capture else None, text=True)

def main():
    root = Path.cwd()
    files = sorted(root.glob("*.py")) + sorted((root/"tools").rglob("*.py"))
    if len(files) < 97 or any(p.is_symlink() or not p.is_file() for p in files):
        raise SystemExit("Check Python inventory (expected at least 97 regular files)")
    names = [str(p.relative_to(root)) for p in files]
    print("Python files:", len(names), flush=True)
    failed = []
    if run("ruff","check","--isolated","--no-cache","--target-version","py314",
           "--select","E9,F821,F822,F823","--output-format","concise",*names).returncode:
        failed.append("Ruff")
    scan = run("bandit","-q","-f","json",*names,capture=True)
    if scan.returncode not in (0,1) or not scan.stdout:
        raise SystemExit("Bandit execution failed")
    report = json.loads(scan.stdout)
    counts = collections.Counter(i["issue_severity"] for i in report["results"])
    scanned = {Path(k).resolve() for k in report["metrics"] if k != "_totals"}
    print("Bandit:",dict(counts),"errors:",len(report["errors"]),flush=True)
    for item in report["results"]:
        print(item["issue_severity"],item["test_id"],item["filename"],item["line_number"])
    if (report["errors"] or set(files)-scanned or set(counts)-{"LOW"}
            or (scan.returncode and not counts)):
        failed.append("Bandit")
    lock = Path("requirements-lock.txt")
    lines = [s.strip() for s in lock.read_text().splitlines() if s.strip() and not s.lstrip().startswith("#")]
    if not lines or not all(re.fullmatch(r"[A-Za-z0-9_.-]+==[A-Za-z0-9_.+!-]+",s) for s in lines):
        raise SystemExit("Expected a fully pinned public package list")
    print("Auditing locked packages:",len(lines),flush=True)
    audit = run("pip_audit","--strict","--no-deps","--disable-pip","--progress-spinner","off",
                "-r",str(lock),"-f","json",capture=True)
    if audit.returncode not in (0,1) or not audit.stdout:
        raise SystemExit("Dependency audit incomplete")
    deps = json.loads(audit.stdout)["dependencies"]
    def key(name,version):
        return (re.sub(r"[-_.]+","-",name.lower()),version)
    expected = {key(*s.split("==")) for s in lines}
    actual = {key(d["name"],d.get("version","")) for d in deps}
    if expected != actual or audit.returncode:
        failed.append("pip-audit")
    for dep in deps:
        if "skip_reason" in dep or dep.get("vulns"):
            print(dep["name"],dep.get("skip_reason",""),[v["id"] for v in dep.get("vulns",[])])
            if "pip-audit" not in failed:
                failed.append("pip-audit")
    if failed:
        raise SystemExit("REVIEW REQUIRED: "+", ".join(failed))
    print("QUALITY CHECKS PASSED")

if __name__ == "__main__":
    main()
