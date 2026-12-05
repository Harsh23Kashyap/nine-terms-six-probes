"""Separate validation of the sealed extension run, written from PROTOCOL.md and the paper's equations.

Reads results/extension/{per_probe,decision}.json, progress.jsonl, results/freeze.json, the inputs lock and
the held-out PFM files. Imports nothing from src/ or scripts/. Writes results/extension-validation.json.
Run: environment/.venv/bin/python -B validate/validate_extension.py
"""
import copy
import hashlib
import itertools
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.environ.get("PROBE_CACHE", os.path.join(PKG, "..", "..", "cache", "datasets", "debevec-light-probes"))
OUT = os.environ.get("VALIDATION_OUT", os.path.join(PKG, "results", "extension-validation.json"))
PFM_PROBE = "kitchen"
TOL = 1e-9
# PROTOCOL.md, Hypothesis and Analysis plan.
ALPHA, C_MIN, DROP_MIN, TIE_PP, MIN_MECH, N_COHORT = 0.05, 0.3, 0.5, 0.25, 2, 6
DEV = {"grace", "rnl", "stpeters"}
PROTOCOL_PHRASES = ["p of at most 0.05", "C of at least 0.3", "at most 0.25 percentage points",
                    "at least 2 held-out probes", "n = 6", "1e-9 absolute", "brightest 1%"]
# Paper Eq. 3 (basis constants) and Eq. 13 (irradiance constants).
Y0, Y1, Y2, Y20, Y22 = 0.282095, 0.488603, 1.092548, 0.315392, 0.546274
C1, C2, C3, C4, C5 = 0.429043, 0.511664, 0.743125, 0.886227, 0.247708


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def pfm_header(path):
    with open(path, "rb") as f:
        kind = f.readline().strip()
        w, h = (int(t) for t in f.readline().split())
        scale = float(f.readline())
        return kind, w, h, scale, f.tell()


def read_pfm(path):
    kind, w, h, scale, start = pfm_header(path)
    with open(path, "rb") as f:
        f.seek(start)
        data = np.frombuffer(f.read(w * h * 12), dtype="<f4" if scale < 0 else ">f4")
    assert kind == b"PF" and data.size == w * h * 3
    return data.reshape(h, w, 3)[::-1].astype(np.float64)


def angular(w):
    """Angular-map directions, pixel solid angles (2 pi / w)^2 sin(theta)/theta, and the unit-disk mask."""
    i, j = np.meshgrid(np.arange(w, dtype=np.float64), np.arange(w, dtype=np.float64), indexing="ij")
    v, u = (w / 2 - i) / (w / 2), (j - w / 2) / (w / 2)
    r = np.sqrt(u * u + v * v)
    theta, phi = np.pi * r, np.arctan2(v, u)
    d = np.stack([np.sin(theta) * np.cos(phi), np.sin(theta) * np.sin(phi), np.cos(theta)], axis=-1)
    sinc = np.where(theta > 0, np.sin(theta) / np.where(theta > 0, theta, 1.0), 1.0)
    return d, (2 * np.pi / w) ** 2 * sinc, r <= 1.0


def basis(d):
    x, y, z = d[:, 0], d[:, 1], d[:, 2]
    return np.stack([np.full_like(x, Y0), Y1 * y, Y1 * z, Y1 * x, Y2 * x * y, Y2 * y * z,
                     Y20 * (3 * z * z - 1), Y2 * x * z, Y22 * (x * x - y * y)], axis=1)


def irradiance9(L, n):
    x, y, z = (n[:, k:k + 1] for k in range(3))
    L00, L1m1, L10, L11, L2m2, L2m1, L20, L21, L22 = L
    return (C1 * L22 * (x * x - y * y) + C3 * L20 * z * z + C4 * L00 - C5 * L20
            + 2 * C1 * (L2m2 * x * y + L21 * x * z + L2m1 * y * z) + 2 * C2 * (L11 * x + L1m1 * y + L10 * z))


def errors(img, normal_res=128, k=4):
    w = img.shape[0]
    d, dom, mask = angular(w)
    weighted = img[mask] * dom[mask][:, None]
    T = weighted.sum(axis=0)
    L = basis(d[mask]).T @ weighted
    nd, ndom, nmask = angular(normal_res)
    normals, nw = nd[nmask], ndom[nmask]
    e9 = irradiance9(L, normals)
    m = np.where(mask, dom, 0.0)[..., None]
    power = (img * m).reshape(w // k, k, w // k, k, 3).sum(axis=(1, 3)).reshape(-1, 3)
    dirs = (d * m).reshape(w // k, k, w // k, k, 3).sum(axis=(1, 3)).reshape(-1, 3)
    norm = np.linalg.norm(dirs, axis=1)
    keep = norm > 0
    dirs, power = dirs[keep] / norm[keep, None], power[keep]
    ref = np.empty_like(e9)
    for s in range(0, len(normals), 512):
        ref[s:s + 512] = np.maximum(normals[s:s + 512] @ dirs.T, 0.0) @ power
    mean_err = np.abs(e9.mean(axis=1) - ref.mean(axis=1)) / T.mean()
    chan_err = np.abs(e9 - ref) / T
    return {"average": float((mean_err * nw).sum() / nw.sum()), "maximum": float(mean_err.max()),
            "rgb_maximum": chan_err.max(axis=0).tolist(), "T_mean": float(T.mean())}


def brightest_sets(img, frac=0.01):
    """Both readings of 'the brightest pixels that together cover 1%': with and without the crossing pixel."""
    _, dom, mask = angular(img.shape[0])
    inten, w = img[mask].mean(axis=1), dom[mask]
    order = np.argsort(-inten, kind="stable")
    cum, target = np.cumsum(w[order]), frac * w.sum()
    n_incl = int(np.searchsorted(cum, target, side="left")) + 1
    n_excl = int(np.searchsorted(cum, target, side="right"))
    total = (inten * w).sum()
    sets = {"with crossing pixel": order[:n_incl], "without crossing pixel": order[:n_excl]}
    conc = {name: float((inten[s] * w[s]).sum() / total) for name, s in sets.items()}
    peak = float(inten.max() / (total / w.sum()))
    return sets, conc, peak, mask, w


def removed_image(img, top, mask, w):
    flat = img[mask].copy()
    others = np.ones(len(flat), dtype=bool)
    others[top] = False
    flat[top] = (flat[others] * w[others, None]).sum(axis=0) / w[others].sum()
    out = img.copy()
    out[mask] = flat
    return out


def recompute_from_pfm(name):
    img = read_pfm(os.path.join(CACHE, f"{name}_probe.pfm"))
    base = errors(img)
    sets, conc, peak, mask, w = brightest_sets(img)
    removal = {}
    for label, top in sets.items():
        e = errors(removed_image(img, top, mask, w))
        removal[label] = {"maximum_T_of_modified": e["maximum"],
                          "maximum_T_of_original": e["maximum"] * e["T_mean"] / base["T_mean"]}
    return {"width": img.shape[0], "average": base["average"], "maximum": base["maximum"],
            "rgb_maximum": base["rgb_maximum"], "concentration": conc, "peak_to_mean": peak, "removal": removal}


def ranks(vals):
    """Ordinal ranks; ties keep the probe-name order (PROTOCOL.md, Analysis plan)."""
    r = [0] * len(vals)
    for k, i in enumerate(sorted(range(len(vals)), key=lambda i: vals[i])):
        r[i] = k + 1
    return r


def rank_sq(a, b):
    return sum((x - y) ** 2 for x, y in zip(ranks(a), ranks(b)))


def rho_of(s, n):
    return 1 - 6 * s / (n * (n * n - 1))


def exact_hits(s_obs, n):
    """Orders with rho at least the observed one, i.e. a rank-difference sum no larger."""
    return sum(1 for p in itertools.permutations(range(n)) if sum((k - q) ** 2 for k, q in enumerate(p)) <= s_obs)


def verdict_of(p, rho_c, rho_p, rows, need_two_for_null=True):
    mech = {n: r for n, r in rows.items() if r["concentration_1pct"] >= C_MIN}
    enough = len(mech) >= MIN_MECH
    mech_ok = enough and all(r["drop_fraction"] >= DROP_MIN for r in mech.values())
    null = (enough or not need_two_for_null) and all(r["removal_shift_pp"] <= TIE_PP for r in mech.values())
    if p <= ALPHA and rho_c >= rho_p and mech_ok:
        return "supported", mech, mech_ok
    if p > ALPHA and null:
        return "not supported", mech, mech_ok
    return "inconclusive", mech, mech_ok


def close(a, b, tol=TOL):
    return a is not None and b is not None and abs(a - b) <= tol


def content_checks(rows, decision, progress, heldout, widths, pfm):
    """Every check that depends on the result contents; the planted corruptions are run through these."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    names = sorted(rows)
    add("cohort is the 6 held-out probes of the inputs lock", set(names) == heldout and len(names) == N_COHORT,
        f"{len(names)} probes: {', '.join(names)}")
    add("no development probe in the cohort", not (set(names) & DEV), f"overlap: {sorted(set(names) & DEV)}")
    add("decision n equals the cohort size", decision.get("n") == len(names) == N_COHORT, f"n = {decision.get('n')}")
    add("width of every probe matches its PFM header",
        all(rows[n].get("width") == widths.get(n) for n in names), json.dumps({n: rows[n].get("width") for n in names}))
    prog = {p["probe"]: p["maximum"] for p in progress}
    add("progress log has one line per cohort probe", sorted(prog) == names and len(progress) == len(names),
        f"{len(progress)} lines")
    add("progress maximum equals per_probe maximum", all(prog.get(n) == rows[n]["maximum"] for n in names))
    add("drop_fraction = 1 - maximum_brightest_removed / maximum",
        all(close(rows[n]["drop_fraction"], 1 - rows[n]["maximum_brightest_removed"] / rows[n]["maximum"], 1e-12)
            for n in names))
    add("removal_shift_pp = 100 |maximum - maximum_brightest_removed|",
        all(close(rows[n]["removal_shift_pp"], 100 * abs(rows[n]["maximum"] - rows[n]["maximum_brightest_removed"]),
                  1e-12) for n in names))
    add("average <= maximum (channel mean and each channel)",
        all(rows[n]["average"] <= rows[n]["maximum"]
            and all(a <= m for a, m in zip(rows[n]["rgb"]["average"], rows[n]["rgb"]["maximum"])) for n in names))
    add("channel-mean maximum <= largest channel maximum (bound from |sum| <= sum ||)",
        all(rows[n]["maximum"] <= max(rows[n]["rgb"]["maximum"]) + 1e-15 for n in names))
    add("channel-mean average <= largest channel average",
        all(rows[n]["average"] <= max(rows[n]["rgb"]["average"]) + 1e-15 for n in names))
    add("C in [0, 1] and peak-to-mean >= 1",
        all(0 <= rows[n]["concentration_1pct"] <= 1 and rows[n]["peak_to_mean"] >= 1 for n in names))

    n = len(names)
    conc = [rows[k]["concentration_1pct"] for k in names]
    peak = [rows[k]["peak_to_mean"] for k in names]
    maxe = [rows[k]["maximum"] for k in names]
    s_c, s_p = rank_sq(conc, maxe), rank_sq(peak, maxe)
    rho_c, rho_p = rho_of(s_c, n), rho_of(s_p, n)
    hits, total = exact_hits(s_c, n), math.factorial(n)
    p = hits / total
    add("rho(C, maximum) matches decision.json", close(rho_c, decision.get("rho_concentration"), 1e-12),
        f"recomputed {rho_c:.12f}, file {decision.get('rho_concentration')}")
    add("exact one-sided p matches decision.json", close(p, decision.get("p_concentration"), 1e-12),
        f"recomputed {hits} of {total} = {p:.12f}, file {decision.get('p_concentration')}")
    add("rho(peak-to-mean, maximum) matches decision.json", close(rho_p, decision.get("rho_peak_to_mean"), 1e-12),
        f"recomputed {rho_p:.12f}, file {decision.get('rho_peak_to_mean')}")
    verdict, mech, mech_ok = verdict_of(p, rho_c, rho_p, rows)
    alt_verdict = verdict_of(p, rho_c, rho_p, rows, need_two_for_null=False)[0]
    add("verdict matches the protocol rule", verdict == decision.get("verdict"),
        f"recomputed {verdict} (same under the reading without the 2-probe floor for the null: {alt_verdict == verdict}),"
        f" file {decision.get('verdict')}")
    fm = decision.get("mechanism_probes") or {}
    add("mechanism probe set and drops match", sorted(fm) == sorted(mech)
        and all(close(fm[k], mech[k]["drop_fraction"], 1e-12) for k in mech), f"recomputed {sorted(mech)}")
    add("mechanism_pass matches", decision.get("mechanism_pass") == mech_ok, f"recomputed {mech_ok}")
    add("paper 5% maximum flags match", decision.get("paper_5pct_holds") == {k: rows[k]["maximum"] < 0.05 for k in names})
    add("paper 1% average flags match",
        decision.get("paper_1pct_average_holds") == {k: rows[k]["average"] < 0.01 for k in names})

    r = rows.get(PFM_PROBE)
    if r is None:
        add(f"{PFM_PROBE} recomputed from its PFM", False, f"{PFM_PROBE} missing from per_probe.json")
    else:
        add(f"{PFM_PROBE} maximum recomputed from PFM", close(pfm["maximum"], r["maximum"]),
            f"recomputed {pfm['maximum']:.15f}, file {r['maximum']:.15f}")
        add(f"{PFM_PROBE} average recomputed from PFM", close(pfm["average"], r["average"]),
            f"recomputed {pfm['average']:.15f}, file {r['average']:.15f}")
        add(f"{PFM_PROBE} per-channel maxima recomputed from PFM",
            all(close(a, b) for a, b in zip(pfm["rgb_maximum"], r["rgb"]["maximum"])))
        add(f"{PFM_PROBE} peak-to-mean recomputed from PFM", close(pfm["peak_to_mean"], r["peak_to_mean"], 1e-9 * r["peak_to_mean"]),
            f"recomputed {pfm['peak_to_mean']:.12f}, file {r['peak_to_mean']:.12f}")
        lo, hi = sorted(pfm["concentration"].values())
        matched = [k for k, v in pfm["concentration"].items() if close(v, r["concentration_1pct"])]
        add(f"{PFM_PROBE} C within the bracket the 1% wording allows", lo - TOL <= r["concentration_1pct"] <= hi + TOL,
            f"bracket [{lo:.12f}, {hi:.12f}], file {r['concentration_1pct']:.12f}, equal to 1e-9 under: {matched}")
        rem_ok = [f"{k}, {t}" for k in matched for t, v in pfm["removal"][k].items()
                  if close(v, r["maximum_brightest_removed"])]
        add(f"{PFM_PROBE} maximum with brightest 1% removed recomputed (same set as C)", bool(rem_ok),
            f"file {r['maximum_brightest_removed']:.15f}; recomputed {json.dumps(pfm['removal'])}; matched: {rem_ok}")
    return checks, {"rho_concentration": rho_c, "p_concentration": p, "orders_at_least_as_extreme": hits,
                    "orders_total": total, "rho_peak_to_mean": rho_p, "verdict": verdict,
                    "mechanism_probes": sorted(mech), "mechanism_pass": mech_ok}


def reported_checks(rows):
    """Counts and rounded numbers stated in the stage 9 record (CONTINUATION.md, LOCAL_STATUS.json) and PROTOCOL.md."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": "reported: " + name, "ok": bool(ok), "detail": detail})

    names = sorted(rows)
    n = len(names)
    conc = [rows[k]["concentration_1pct"] for k in names]
    peak = [rows[k]["peak_to_mean"] for k in names]
    maxe = [rows[k]["maximum"] for k in names]
    s_c = rank_sq(conc, maxe)
    add("rho 0.543, p 0.149, 107 of 720", round(rho_of(s_c, n), 3) == 0.543 and exact_hits(s_c, n) == 107
        and round(107 / 720, 3) == 0.149, f"S = {s_c}, hits {exact_hits(s_c, n)}")
    add("rho for peak-to-mean 0.143", round(rho_of(rank_sq(peak, maxe), n), 3) == 0.143)
    crit = min(rho_of(s, 6) for s in range(0, 71, 2) if exact_hits(s, 6) / 720 <= ALPHA)
    add("critical rho at n = 6 is 0.8286", round(crit, 4) == 0.8286, f"{crit:.6f}")
    two5, two6 = exact_hits(4, 5) / 120, exact_hits(4, 6) / 720
    add("two swaps: n = 5 rho 0.8 p 0.0667, n = 6 rho 0.8857 p 0.0167",
        round(rho_of(4, 5), 4) == 0.8 and round(two5, 4) == 0.0667 and round(rho_of(4, 6), 4) == 0.8857
        and round(two6, 4) == 0.0167, f"p5 {two5:.4f}, p6 {two6:.4f}")
    mech = [k for k in names if rows[k]["concentration_1pct"] >= C_MIN]
    add("2 of 6 probes with C >= 0.3 (galileo, kitchen)", mech == ["galileo", "kitchen"])
    g, k = rows["galileo"], rows["kitchen"]
    add("galileo 90.1%, 3.33% to 0.33%", round(100 * g["drop_fraction"], 1) == 90.1 and round(100 * g["maximum"], 2) == 3.33
        and round(100 * g["maximum_brightest_removed"], 2) == 0.33)
    add("kitchen 44.3%, 3.14% to 1.75%", round(100 * k["drop_fraction"], 1) == 44.3 and round(100 * k["maximum"], 2) == 3.14
        and round(100 * k["maximum_brightest_removed"], 2) == 1.75)
    add("1 of 2 reached the 50% target", sum(rows[m]["drop_fraction"] >= DROP_MIN for m in mech) == 1)
    add("moves of 3.00 and 1.39 points", round(g["removal_shift_pp"], 2) == 3.00 and round(k["removal_shift_pp"], 2) == 1.39)
    avg_top = max(names, key=lambda m: rows[m]["average"])
    max_top = max(names, key=lambda m: rows[m]["maximum"])
    add("average under 1% on 6 of 6, galileo highest at 0.996%", sum(rows[m]["average"] < 0.01 for m in names) == 6
        and avg_top == "galileo" and round(100 * rows[avg_top]["average"], 3) == 0.996)
    add("maximum under 5% on 6 of 6, uffizi highest at 3.53%", sum(rows[m]["maximum"] < 0.05 for m in names) == 6
        and max_top == "uffizi" and round(100 * rows[max_top]["maximum"], 2) == 3.53)
    over = sorted((m, c) for m in names for c, a in enumerate(rows[m]["rgb"]["average"]) if a >= 0.01)
    add("16 of 18 channel averages under 1%; galileo blue 1.09%, kitchen blue 1.05% over",
        18 - len(over) == 16 and over == [("galileo", 2), ("kitchen", 2)]
        and round(100 * rows["galileo"]["rgb"]["average"][2], 2) == 1.09
        and round(100 * rows["kitchen"]["rgb"]["average"][2], 2) == 1.05, f"over: {over}")
    add("18 of 18 channel maxima under 5%", sum(x < 0.05 for m in names for x in rows[m]["rgb"]["maximum"]) == 18)
    mins = [(x, m, c) for m in names for c, x in enumerate(rows[m]["rgb"]["min_e9_over_T"])]
    add("lowest 9-term irradiance positive on 18 of 18, smallest 0.00088 of T (building blue)",
        sum(x > 0 for x, _, _ in mins) == 18 and min(mins)[1:] == ("building", 2) and round(min(mins)[0], 5) == 0.00088)
    stated = {"beach": 14.4, "building": 7.0, "campus": 4.9, "uffizi": -0.2}
    add("drop fractions under C 0.3: beach 14.4, building 7.0, campus 4.9, uffizi -0.2",
        all(round(100 * rows[m]["drop_fraction"], 1) == v for m, v in stated.items())
        and sorted(stated) == sorted(set(names) - set(mech)))
    rc, re_ = ranks(conc), ranks(maxe)
    u = names.index("uffizi")
    add("uffizi C 0.144, rank 3 of 6 on C, rank 6 of 6 on error",
        round(rows["uffizi"]["concentration_1pct"], 3) == 0.144 and rc[u] == 3 and re_[u] == 6, f"ranks {rc[u]}, {re_[u]}")
    return checks


def file_checks(lock):
    checks = []
    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))["files"]
    bad = [rel for rel, digest in seal.items() if sha(os.path.join(PKG, rel)) != digest]
    checks.append({"name": "sealed files match results/freeze.json", "ok": not bad,
                   "detail": f"{len(seal) - len(bad)} of {len(seal)} match; changed: {bad}"})
    bad, widths = [], {}
    for fname, meta in lock["heldout"].items():
        path = os.path.join(CACHE, fname)
        if sha(path) != meta["sha256"] or os.path.getsize(path) != meta["bytes"]:
            bad.append(fname)
        kind, w, h, _, start = pfm_header(path)
        if kind == b"PF" and w == h and start + w * h * 12 == meta["bytes"]:
            widths[fname.replace("_probe.pfm", "")] = w
    checks.append({"name": "held-out probe files match environment/inputs.lock.json (sha256 and bytes)", "ok": not bad,
                   "detail": f"{len(lock['heldout']) - len(bad)} of {len(lock['heldout'])} match; bad: {bad}"})
    text = open(os.path.join(PKG, "PROTOCOL.md")).read()
    missing = [p for p in PROTOCOL_PHRASES if p not in text]
    checks.append({"name": "protocol constants used here are the ones PROTOCOL.md states", "ok": not missing,
                   "detail": f"missing: {missing}"})
    runner = json.load(open(os.path.join(PKG, "results", "extension-run.runner.json")))
    run = json.load(open(os.path.join(PKG, "results", "extension-run.json")))
    checks.append({"name": "extension-run.json keeps every field of the runner's own record",
                   "ok": all(run.get(k) == v for k, v in runner.items()) and runner.get("exit_code") == 0})
    return checks, widths


def corruptions(rows, decision, progress):
    def swap_max(r, d, p):
        r["beach"]["maximum"], r["uffizi"]["maximum"] = r["uffizi"]["maximum"], r["beach"]["maximum"]

    def swap_rows(r, d, p):
        r["galileo"], r["kitchen"] = r["kitchen"], r["galileo"]

    def bump_max(r, d, p):
        r["kitchen"]["maximum"] += 0.001

    def bump_rho(r, d, p):
        d["rho_concentration"] += 0.01

    def drop_probe(r, d, p):
        del r["campus"]

    def add_dev(r, d, p):
        r["grace"] = copy.deepcopy(r["beach"])

    def flip_verdict(r, d, p):
        d["verdict"] = "supported"

    def flip_mech(r, d, p):
        d["mechanism_pass"] = not d["mechanism_pass"]

    def flip_flag(r, d, p):
        d["paper_5pct_holds"]["uffizi"] = not d["paper_5pct_holds"]["uffizi"]

    def cross_c(r, d, p):
        r["beach"]["concentration_1pct"] = 0.31

    return [("reorder: two probes' maximum errors swapped (beach, uffizi)", swap_max),
            ("reorder: two probe rows swapped (galileo, kitchen)", swap_rows),
            ("score change: kitchen maximum error +0.001", bump_max),
            ("score change: rho in decision.json +0.01", bump_rho),
            ("membership change: a probe dropped (campus)", drop_probe),
            ("membership change: a development probe added (grace)", add_dev),
            ("label flip: verdict inconclusive to supported", flip_verdict),
            ("label flip: mechanism_pass flipped", flip_mech),
            ("label flip: uffizi 5% flag flipped", flip_flag),
            ("membership change: beach C moved over 0.3", cross_c)]


def main():
    rel = {k: os.path.join("results", "extension", k) for k in ("per_probe.json", "decision.json", "progress.jsonl")}
    rows = json.load(open(os.path.join(PKG, rel["per_probe.json"])))
    decision = json.load(open(os.path.join(PKG, rel["decision.json"])))
    progress = [json.loads(line) for line in open(os.path.join(PKG, rel["progress.jsonl"])) if line.strip()]
    lock = json.load(open(os.path.join(PKG, "environment", "inputs.lock.json")))
    heldout = {f.replace("_probe.pfm", "") for f in lock["heldout"]}
    fchecks, widths = file_checks(lock)
    pfm = recompute_from_pfm(PFM_PROBE)
    checks, recomputed = content_checks(rows, decision, progress, heldout, widths, pfm)
    checks = fchecks + checks + reported_checks(rows)
    tests = []
    for name, mutate in corruptions(rows, decision, progress):
        r, d, p = copy.deepcopy(rows), copy.deepcopy(decision), copy.deepcopy(progress)
        mutate(r, d, p)
        try:
            failed = [c["name"] for c in content_checks(r, d, p, heldout, widths, pfm)[0] if not c["ok"]]
        except (KeyError, TypeError, ZeroDivisionError) as exc:
            failed = [f"validator raised {type(exc).__name__}: {exc}"]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:6]})
    record = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
              "inputs": {**{v: sha(os.path.join(PKG, v)) for v in rel.values()},
                         "PROTOCOL.md": sha(os.path.join(PKG, "PROTOCOL.md")),
                         f"cache/datasets/debevec-light-probes/{PFM_PROBE}_probe.pfm":
                             sha(os.path.join(CACHE, f"{PFM_PROBE}_probe.pfm"))},
              "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests,
              "recomputed": {"primary_endpoint": recomputed["rho_concentration"], **recomputed,
                             f"{PFM_PROBE}_from_pfm": pfm}}
    with open(OUT, "x") as f:
        json.dump(record, f, indent=1)
    print(f"passed {record['passed']}: {sum(c['ok'] for c in checks)} of {len(checks)} checks, "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected")
    for c in checks:
        if not c["ok"]:
            print("FAILED", c["name"], c["detail"])
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
