"""Run the full frozen-sample analysis; write each stage's output to results/."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
DAYS = [r["op"] for r in csv.DictReader((ROOT / "reference/daylist.csv").open()) if r["in_frozen_sample"] == "True"]
# (log name, script, arguments, extra environment); order is dependency order
STAGES = [
    ("hub_build", "hub_build.py", [], {}),
    ("build_panel", "build_panel.py", [], {}),
    ("asdc_rebuild", "asdc_rebuild.py", [], {}),
    ("premium", "premium.py", [], {}),
    ("tail_split", "tail_split.py", [], {}),
    ("energy_passthrough", "energy_passthrough.py", [], {}),
    ("hub_spread", "hub_spread.py", [], {}),
    ("hub_trend", "hub_trend.py", [], {}),
    ("r6_baseline", "r6_baseline.py", [], {}),
    ("test2_full", "test2_full.py", [], {}),
    ("decomp_v5", "decomp_v5.py", DAYS, {}),
    ("decomp_v5_nocap", "decomp_v5.py", DAYS, {"NO_DA_CAP": "1"}),
    ("agg_v5", "agg_v5.py", [], {}),
    ("item1_agg", "item1_agg.py", [], {}),
    ("as_only", "as_only.py", [], {}),
    ("market_power_build", "market_power.py", ["build", *DAYS], {}),
    ("market_power", "market_power.py", ["report"], {}),
    ("market_power_posthoc", "market_power_posthoc.py", [], {}),
]


def fingerprint(path):
    """SHA-256 of a file, or of the sorted (relative name, SHA-256) list of a directory. _DONE markers and dotfiles are ignored."""
    if path.is_file():
        with path.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()
    h = hashlib.sha256()
    for f in sorted(p for p in path.rglob("*") if p.is_file() and p.name != "_DONE" and not p.name.startswith(".")):
        h.update(f"{f.relative_to(path).as_posix()} {fingerprint(f)}\n".encode())
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--allow-input-drift", action="store_true", help="Allow revised inputs; output is not an exact frozen-sample replication")
    p.add_argument("--paper", action="store_true", help="Also compile the paper with tectonic on PATH")
    p.add_argument("--check-inputs", action="store_true", help="Validate inputs and exit")
    a = p.parse_args()
    os.chdir(ROOT)
    if a.paper and not (ROOT / "paper/main.tex").is_file():
        p.error("The manuscript is not distributed with the code. Place it at paper/main.tex or omit --paper.")
    expected = json.loads((ROOT / "reference/inputs.json").read_text())
    actual, skip = {}, set()
    for name, digest in expected.items():
        path = ROOT / "data" / name
        if not path.exists():
            if name.startswith("posted/"):
                print(f"Missing data/{name}: ERCOT keeps these files for about a month. Skipping the curve validation stage.", flush=True)
                skip.add("asdc_rebuild")
                continue
            p.error(f"Missing data/{name}. See data/README.md for acquisition instructions.")
        actual[name] = fingerprint(path)
        if actual[name] != digest:
            if not a.allow_input_drift:
                p.error(f"Input checksum differs: {name}. See --allow-input-drift for revised provider data.")
            print(f"WARNING: revised input {name}", flush=True)
    print(f"{len(actual)} of {len(expected)} inputs present; checksum check complete.", flush=True)
    if a.check_inputs:
        return
    (ROOT / "results").mkdir(exist_ok=True)
    report = {"python": sys.version, "inputs": actual, "skipped": sorted(skip), "stages": []}
    start = time.monotonic()
    for name, script, argv, extra in STAGES:
        if name in skip:
            continue
        print(f"Running {name} ...", flush=True)
        then = time.monotonic()
        log = ROOT / "results" / f"{name}_out.txt"
        env = dict(os.environ, PYTHONHASHSEED="0", PYTHONWARNINGS="ignore")
        env.pop("NO_DA_CAP", None)
        env.update(extra)
        with log.open("w") as f:
            result = subprocess.run([sys.executable, "-u", f"analysis/{script}", *argv], stdout=f, stderr=subprocess.STDOUT, env=env)
        report["stages"].append({"stage": name, "seconds": round(time.monotonic() - then, 2), "returncode": result.returncode})
        report["seconds"] = round(time.monotonic() - start, 2)
        (ROOT / "results/run.json").write_text(json.dumps(report, indent=2) + "\n")
        if result.returncode:
            print(log.read_text()[-6000:], file=sys.stderr)
            raise SystemExit(f"Failed: {name}; see {log}")
        print(f"  finished in {report['stages'][-1]['seconds']}s", flush=True)
    subprocess.run([sys.executable, "scripts/verify.py"], check=True)
    if a.paper:
        subprocess.run(["tectonic", "paper/main.tex"], check=True)
    print(f"Complete in {time.monotonic() - start:.1f}s. See results/.")


if __name__ == "__main__":
    main()
