"""Compare the clean rerun (results/rerun/pkg/results/extension/) with the first run by the PROTOCOL.md rerun rules.

Floats: 1e-9 absolute. Verdict, rank orders, counts, booleans, probe sets and key sets: exact.
Timestamps in progress.jsonl are excluded. Imports nothing from src/ or scripts/. Writes results/rerun.json.
"""
import gzip
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST = os.path.join(PKG, "results", "extension")
RERUN = os.path.join(PKG, "results", "rerun", "pkg", "results", "extension")
TOL = 1e-9


def walk(a, b, path, diffs, worst):
    if isinstance(a, dict) and isinstance(b, dict):
        if sorted(a) != sorted(b):
            diffs.append({"field": path, "first": sorted(a), "rerun": sorted(b)})
        for k in sorted(set(a) & set(b)):
            walk(a[k], b[k], f"{path}.{k}", diffs, worst)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            diffs.append({"field": path, "first": len(a), "rerun": len(b)})
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", diffs, worst)
    elif isinstance(a, float) and isinstance(b, float):
        worst[0] = max(worst[0], abs(a - b))
        if abs(a - b) > TOL:
            diffs.append({"field": path, "first": a, "rerun": b})
    elif type(a) is not type(b) or a != b:
        diffs.append({"field": path, "first": a, "rerun": b})


def ranks(rows, key):
    names = sorted(rows)
    return [n for n in sorted(names, key=lambda n: rows[n][key])]


def load(d):
    rows = json.load(open(os.path.join(d, "per_probe.json")))
    dec = json.load(open(os.path.join(d, "decision.json")))
    prog = [json.loads(line) for line in open(os.path.join(d, "progress.jsonl")) if line.strip()]
    return rows, dec, [{k: v for k, v in p.items() if k != "time"} for p in prog]


def main():
    (r1, d1, p1), (r2, d2, p2) = load(FIRST), load(RERUN)
    diffs, worst = [], [0.0]
    walk(r1, r2, "per_probe", diffs, worst)
    walk(d1, d2, "decision", diffs, worst)
    walk(p1, p2, "progress", diffs, worst)
    for key in ("concentration_1pct", "peak_to_mean", "maximum", "average", "drop_fraction"):
        if ranks(r1, key) != ranks(r2, key):
            diffs.append({"field": f"rank order of {key}", "first": ranks(r1, key), "rerun": ranks(r2, key)})
    run1 = json.load(open(os.path.join(PKG, "results", "extension-run.runner.json")))
    run2 = json.load(open(os.path.join(PKG, "results", "rerun", "pkg", "results", "extension-run.json")))
    walk(run1, run2, "extension-run (runner record)", diffs, worst)
    receipt = json.load(gzip.open(os.path.join(PKG, "results", "rerun", "receipt-rerun_extension.json.gz")))
    if receipt.get("returncode") != 0:
        diffs.append({"field": "rerun receipt returncode", "first": 0, "rerun": receipt.get("returncode")})
    tests = open(os.path.join(PKG, "results", "rerun", "tests.log")).read()
    started = open(os.path.join(PKG, "results", "rerun", "started.txt")).read().strip()
    finished = open(os.path.join(PKG, "results", "rerun", "finished.txt")).read().strip()
    pkg, toolkit = PKG, os.path.normpath(os.path.join(PKG, "..", "..", "toolkit"))
    cache = os.path.normpath(os.path.join(PKG, "..", "..", "cache", "datasets", "debevec-light-probes"))
    envs = (f"/usr/bin/env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "
            f"PRT_TOOLKIT={toolkit} PROBE_CACHE={cache}")
    py = f"{pkg}/environment/.venv/bin/python"
    record = {
        "label": "clean rerun",
        "environment": ("the locked environment/.venv (uv.lock: Python 3.12.13, numpy 2.3.5, pytest 8.4.2), no new "
                        "build; env -i with only PATH and the two path variables; bytecode off (-B and "
                        "PYTHONDONTWRITEBYTECODE=1), user site off, pytest cache off (-p no:cacheprovider); the 13 "
                        "sealed files and results/freeze.json copied into results/rerun/pkg, whose runner checked the "
                        "seal and the 6 input hashes before running; no __pycache__ or .pytest_cache was created"),
        "commands": [
            "python3 copy of every file in results/freeze.json plus the seal into results/rerun/pkg (shutil.copy2)",
            f"cd {toolkit} && python3 -m prt heavy -- {envs} {py} -B {pkg}/results/rerun/pkg/scripts/with_receipt.py "
            f"{pkg}/results/rerun/receipt-rerun_extension.json.gz -- {envs} {py} -B scripts/run_extension.py",
            f"cd {toolkit} && python3 -m prt heavy -- /usr/bin/env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 "
            f"PYTHONNOUSERSITE=1 {py} -B -m pytest -q -p no:cacheprovider --rootdir {pkg}/results/rerun/pkg "
            f"{pkg}/results/rerun/pkg/tests",
            f"{py} -B validate/compare_rerun.py"],
        "rerun_dir": "results/rerun/pkg/results/extension",
        "started": started, "finished": finished, "receipt": "results/rerun/receipt-rerun_extension.json.gz",
        "receipt_seconds": receipt.get("seconds"), "receipt_returncode": receipt.get("returncode"),
        "tests": tests.strip().splitlines()[-2] if tests.strip() else "",
        "compared": ["per_probe.json: every field of all 6 probes (C, peak-to-mean, averages, maxima, per-channel "
                     "values, removal maximum, drop fraction, shift)",
                     "decision.json: n, rho for C and for peak-to-mean, exact p, mechanism probes and drops, "
                     "mechanism_pass, verdict, both paper-threshold flag sets",
                     "progress.jsonl: probe order and maxima",
                     "rank orders of C, peak-to-mean, maximum, average and drop fraction across the 6 probes",
                     "extension-run.json written by the runner: ran, exit_code, label, outputs"],
        "excluded_fields": ["progress.jsonl time", "run timings (receipt seconds are reported, not compared)"],
        "tolerances": {"floats": "1e-9 absolute (PROTOCOL.md, Rerun tolerance)",
                       "verdict, rank orders, counts, booleans, probe and key sets": "exact"},
        "max_abs_float_difference": worst[0],
        "matched": not diffs, "differences": diffs}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(record, f, indent=1)
    print(f"matched {record['matched']}; {len(diffs)} differences; largest float difference {worst[0]:.3g}")
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
