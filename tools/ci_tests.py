"""Run the public ERNESTO tests from the repository root."""
import os
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0, str(root))
protected = ("pilot.json", "benchmark.json", "research/benchmark/datasets",
             "research/academic_v10", "reviews", ".ernesto", ".env")
for name in protected:
    if os.path.lexists(name):
        raise SystemExit(f"Private or pending path in public tree: {name}")
if sys.argv[1:] == ["--check-only"]:
    print("Dataset exclusion check passed")
    raise SystemExit(0)

# These modules read pilot.json or benchmark.json directly.
private = {"test_v02", "test_v03", "test_v04", "test_v05"}
modules = sorted(p.stem for p in root.glob("test*.py") if p.stem not in private)
print("Local-only modules:", ", ".join(sorted(private)), flush=True)
print("Public modules:", len(modules), flush=True)
if len(modules) < 39:
    raise SystemExit("Expected at least 39 public test modules")
suite = unittest.defaultTestLoader.loadTestsFromNames(modules)
if not suite.countTestCases():
    raise SystemExit("No tests collected")
result = unittest.TextTestRunner(verbosity=1).run(suite)
raise SystemExit(0 if result.wasSuccessful() else 1)
