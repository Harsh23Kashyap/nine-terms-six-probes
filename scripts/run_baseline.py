"""Baseline on the development slice (the paper's 3 probes): T1, T2 and T3 of BASELINE_FIDELITY.md."""
import json
import os
import time

import numpy as np

import common
import shirr
from prt import integrity

DEV = ["grace", "rnl", "stpeters"]
T1_TOL, T2_TOL = 2e-5, 0.0051


def main(pkg=common.PKG, cache=common.CACHE):
    out_dir = os.path.join(pkg, "results", "baseline")
    progress = os.path.join(out_dir, "progress.jsonl")
    fig = json.load(open(os.path.join(pkg, "tests", "fixtures", "figure2.json")))
    coeffs, t2, t3 = {}, {}, {}
    for name in DEV:
        path = os.path.join(cache, f"{name}_probe.pfm")
        img = shirr.read_pfm(path)
        L = shirr.prefilter(img)
        coeffs[name] = {"width": img.shape[0], "input_sha256": integrity.sha256_file(path), "rgb": L.tolist()}
        scaled = L * fig["scale_to_program_output"][name]
        diff = np.abs(scaled - np.array(fig["rgb"][name]))
        t2[name] = {"max_abs_diff": float(diff.max()), "within": int((diff <= T2_TOL).sum()), "n": int(diff.size),
                    "scaled_ours_4dp": np.round(scaled, 4).tolist()}
        stats = shirr.error_stats(img)
        ok = all(a < 0.01 for a in stats["mean"]["average"] + stats["rgb"]["average"]) and \
            all(m < 0.05 for m in stats["mean"]["maximum"] + stats["rgb"]["maximum"])
        t3[name] = {"pass": ok, **stats}
        integrity.append_progress(progress, {"probe": name, "t2_max_abs_diff": t2[name]["max_abs_diff"],
                                             "t3_pass": ok, "time": time.strftime("%Y-%m-%dT%H:%M:%S")})

    t1 = {"available": False}
    printed_path = os.path.join(pkg, "private", "third_party", "prefilter_printed_grace.json")
    if os.path.exists(printed_path):
        printed = np.array(json.load(open(printed_path))["rgb"])
        diff = np.abs(np.array(coeffs["grace"]["rgb"]) - printed)
        t1 = {"available": True, "max_abs_diff": float(diff.max()), "within": int((diff <= T1_TOL).sum()),
              "n": int(diff.size), "pass": bool((diff <= T1_TOL).all())}

    fidelity = {
        "label": "actual local execution",
        "T1_printed_grace": t1,
        "T2_figure2": {"per_probe": t2, "within": sum(v["within"] for v in t2.values()),
                       "n": sum(v["n"] for v in t2.values()),
                       "pass": all(v["within"] == v["n"] for v in t2.values())},
        "T3_errors": {"settings": {"normal_res": 128, "block": 4, "normalizer": "sum of L dOmega over the probe"},
                      "per_probe": t3, "pass": all(v["pass"] for v in t3.values())},
    }
    with integrity.open_new(os.path.join(out_dir, "coefficients.json")) as f:
        json.dump({"order": shirr.NAMES, "probes": coeffs}, f, indent=1)
    with integrity.open_new(os.path.join(out_dir, "fidelity.json")) as f:
        json.dump(fidelity, f, indent=1)
    print(json.dumps({"T1": t1.get("pass"), "T1_max": t1.get("max_abs_diff"), "T2": fidelity["T2_figure2"]["pass"],
                      "T2_within": f'{fidelity["T2_figure2"]["within"]}/{fidelity["T2_figure2"]["n"]}',
                      "T3": fidelity["T3_errors"]["pass"]}))


if __name__ == "__main__":
    main()
