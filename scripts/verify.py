"""Compare the analysis logs in results/ with reference/logs/. Whitespace is normalized; every printed number must match."""
from pathlib import Path
import difflib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
refs = sorted((ROOT / "reference/logs").glob("*_out.txt"))
if not refs:
    sys.exit("No reference logs found in reference/logs/")
run = ROOT / "results/run.json"
if not run.is_file():
    sys.exit("No results/run.json; run scripts/reproduce.py first")
skipped = set(json.loads(run.read_text()).get("skipped", []))
# pandas prints the storage class of a text column, which depends on how the price file was read. It is not a result.
lines = lambda p: [" ".join(x.split()).replace("ArrowStringArray", "StringArray") for x in p.read_text().splitlines() if x.strip()]
failures, checked = [], 0
for ref in refs:
    if ref.name.removesuffix("_out.txt") in skipped:
        print(f"skipped {ref.name}")
        continue
    new = ROOT / "results" / ref.name
    checked += 1
    if not new.is_file():
        failures.append(f"{ref.name} (missing)")
    elif lines(ref) != lines(new):
        failures.append(ref.name)
        print("\n".join(difflib.unified_diff(lines(ref), lines(new), f"reference/logs/{ref.name}", f"results/{ref.name}", lineterm="")))
if failures:
    sys.exit("Baseline differences: " + ", ".join(failures))
print(f"PASS: {checked} analysis logs match the reference.")
