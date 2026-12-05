"""Discriminating-power check on the development slice (the paper's 3 probes), run before the seal."""
import json
import os

import common
import shirr
from prt import integrity

DEV = ["grace", "rnl", "stpeters"]


def main(pkg=common.PKG, cache=common.CACHE):
    rows = {}
    for name in DEV:
        img = shirr.read_pfm(os.path.join(cache, f"{name}_probe.pfm"))
        base = shirr.error_stats(img, normal_res=128, block=4)["mean"]
        fine_ref = shirr.error_stats(img, normal_res=128, block=2)["mean"]
        fine_normals = shirr.error_stats(img, normal_res=256, block=4)["mean"]
        removed = shirr.error_stats(shirr.remove_brightest(img), normal_res=128, block=4)["mean"]
        rows[name] = {
            "average": base["average"][0], "maximum": base["maximum"][0],
            "maximum_block2": fine_ref["maximum"][0], "maximum_normals256": fine_normals["maximum"][0],
            "resolution_shift_pp": 100 * max(abs(fine_ref["maximum"][0] - base["maximum"][0]),
                                             abs(fine_normals["maximum"][0] - base["maximum"][0])),
            "concentration_1pct": shirr.concentration(img), "peak_to_mean": shirr.peak_to_mean(img),
            "maximum_brightest_removed": removed["maximum"][0],
        }
    ordering = {n: r["average"] < r["maximum"] < 0.05 < 0.09375 for n, r in rows.items()}
    record = {
        "label": "actual local execution (development slice, before the seal)",
        "settings": {"normal_res": 128, "block": 4, "signal": "mean of RGB", "normalizer": "sum of L dOmega"},
        "per_probe": rows,
        "paper_ordering_average_lt_maximum_lt_5pct_lt_bound": ordering,
        "max_resolution_shift_pp": max(r["resolution_shift_pp"] for r in rows.values()),
        "resolution_floor_pp": 0.25,
        "critical_rho_one_sided_005": {str(n): shirr.critical_rho(n) for n in (4, 5, 6)},
        "exact_p_rho_1": {str(n): shirr.spearman_exact_p(1.0, n) for n in (3, 4, 5, 6)},
    }
    record["resolves_endpoint"] = record["max_resolution_shift_pp"] < record["resolution_floor_pp"]
    with integrity.open_new(os.path.join(pkg, "results", "dev", "discriminating-power.json")) as f:
        json.dump(record, f, indent=1)
    print(json.dumps({k: record[k] for k in ("paper_ordering_average_lt_maximum_lt_5pct_lt_bound", "max_resolution_shift_pp",
                                             "resolves_endpoint", "critical_rho_one_sided_005")}))
    for n, r in rows.items():
        print(n, {k: round(v, 5) for k, v in r.items()})


if __name__ == "__main__":
    main()
