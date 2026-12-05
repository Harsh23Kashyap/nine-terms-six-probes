"""Sealed extension run on the 6 held-out probes (PROTOCOL.md). Refuses to start on a broken seal or an existing result."""
import json
import os
import sys
import time

import common
import shirr
from prt import integrity

HELDOUT = ["beach", "building", "campus", "galileo", "kitchen", "uffizi"]
ALPHA, C_MECH, DROP_MIN, TIE_PP, MIN_MECH = 0.05, 0.3, 0.5, 0.25, 2


def preflight(pkg):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal: results/freeze.json is missing"]
    problems = integrity.check_seal(pkg)
    if os.path.exists(os.path.join(pkg, "results", "extension")):
        problems.append("results/extension exists; first results are never overwritten")
    return problems


def decide(rows):
    names = sorted(rows)
    conc = [rows[n]["concentration_1pct"] for n in names]
    peak = [rows[n]["peak_to_mean"] for n in names]
    maxe = [rows[n]["maximum"] for n in names]
    rho_c, rho_p = shirr.spearman(conc, maxe), shirr.spearman(peak, maxe)
    mech = {n: rows[n]["drop_fraction"] for n in names if rows[n]["concentration_1pct"] >= C_MECH}
    mech_ok = len(mech) >= MIN_MECH and all(d >= DROP_MIN for d in mech.values())
    mech_null = len(mech) >= MIN_MECH and all(rows[n]["removal_shift_pp"] <= TIE_PP for n in mech)
    p_c = shirr.spearman_exact_p(rho_c, len(names))
    if p_c <= ALPHA and rho_c >= rho_p and mech_ok:
        verdict = "supported"
    elif p_c > ALPHA and mech_null:
        verdict = "not supported"
    else:
        verdict = "inconclusive"
    return {"n": len(names), "rho_concentration": rho_c, "p_concentration": p_c,
            "rho_peak_to_mean": rho_p, "mechanism_probes": mech, "mechanism_pass": mech_ok, "verdict": verdict,
            "paper_5pct_holds": {n: rows[n]["maximum"] < 0.05 for n in names},
            "paper_1pct_average_holds": {n: rows[n]["average"] < 0.01 for n in names}}


def main(pkg=common.PKG, cache=common.CACHE):
    problems = preflight(pkg)
    if problems:
        print("refusing to run:\n  " + "\n  ".join(problems))
        return 2
    lock = json.load(open(os.path.join(pkg, "environment", "inputs.lock.json")))["heldout"]
    out_dir = os.path.join(pkg, "results", "extension")
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    rows = {}
    for name in HELDOUT:
        path = os.path.join(cache, f"{name}_probe.pfm")
        if integrity.sha256_file(path) != lock[f"{name}_probe.pfm"]["sha256"]:
            print(f"refusing to run: {name}_probe.pfm does not match environment/inputs.lock.json")
            return 3
        img = shirr.read_pfm(path)
        stats = shirr.error_stats(img)
        removed = shirr.error_stats(shirr.remove_brightest(img))
        m, mr = stats["mean"]["maximum"][0], removed["mean"]["maximum"][0]
        rows[name] = {"width": img.shape[0], "average": stats["mean"]["average"][0], "maximum": m,
                      "rgb": stats["rgb"], "concentration_1pct": shirr.concentration(img),
                      "peak_to_mean": shirr.peak_to_mean(img), "maximum_brightest_removed": mr,
                      "drop_fraction": 1 - mr / m, "removal_shift_pp": 100 * abs(m - mr)}
        integrity.append_progress(progress, {"probe": name, "maximum": m, "time": time.strftime("%Y-%m-%dT%H:%M:%S")})
    with integrity.open_new(os.path.join(out_dir, "per_probe.json")) as f:
        json.dump(rows, f, indent=1)
    with integrity.open_new(os.path.join(out_dir, "decision.json")) as f:
        json.dump(decide(rows), f, indent=1)
    with integrity.open_new(os.path.join(pkg, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0, "label": "actual local execution",
                   "outputs": ["results/extension/per_probe.json", "results/extension/decision.json",
                               "results/extension/progress.jsonl"]}, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
