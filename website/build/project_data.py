"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
# The shared probe cache sits two levels above the package on the build laptop; the batch copy may not carry it.
CACHE_ROOT = os.environ.get("PROBE_CACHE_ROOT", os.path.join(PKG, "..", ".."))

C_FLOOR = 0.3
# Claims that state a held-out probe's own values; every other probe is covered only by the cohort claims.
PROBE_CLAIMS = {"galileo": ["C5"], "kitchen": ["C6"], "uffizi": ["C7", "C16"]}
COHORT_CLAIMS = ["C4", "C8"]


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def check_validations():
    checked, absent = [], []
    names = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert names, "no validation results"
    for name in names:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            path = os.path.join(CACHE_ROOT if rel.startswith("cache/") else PKG, rel)
            if rel.startswith("cache/") and not os.path.exists(path):
                absent.append(rel)
                continue
            assert sha256(path) == digest, f"{rel} changed after {name}"
            checked.append(rel)
    return sorted(set(checked)), sorted(set(absent))


def ranks(values):
    """Rank 1 is the highest value."""
    order = sorted(values, key=lambda k: -values[k])
    return {k: i + 1 for i, k in enumerate(order)}


def build():
    checked, absent = check_validations()
    rerun = load("results/rerun.json")
    assert rerun["matched"] is True, "clean rerun did not match"
    per_probe = load("results/extension/per_probe.json")
    decision = load("results/extension/decision.json")
    assert sorted(per_probe) == sorted(decision["paper_5pct_holds"]), "probe sets differ"
    claims = load("claims.json")["claims"]
    by_id = {c["id"]: c for c in claims}
    for name, ids in PROBE_CLAIMS.items():
        for cid in ids:
            assert name in by_id[cid]["text"], f"{cid} does not name {name}"
    rank_c = ranks({k: v["concentration_1pct"] for k, v in per_probe.items()})
    rank_e = ranks({k: v["maximum"] for k, v in per_probe.items()})
    probes = []
    for name in sorted(per_probe, key=lambda k: rank_c[k]):
        probes.append({
            "name": name,
            "rank_c": rank_c[name],
            "rank_error": rank_e[name],
            "c_at_least_floor": per_probe[name]["concentration_1pct"] >= C_FLOOR,
            "mechanism_probe": name in decision["mechanism_probes"],
            "average_under_paper_bound": decision["paper_1pct_average_holds"][name],
            "maximum_under_paper_bound": decision["paper_5pct_holds"][name],
            "claim_ids": PROBE_CLAIMS.get(name, []),
        })
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "evidence", "display_values")} for c in claims],
        "probes": probes,
        "cohort_claim_ids": COHORT_CLAIMS,
        "verdict": decision["verdict"],
        "inputs_hash_checked": checked,
        "inputs_not_present_here": absent,
    }
    return data


def digest(data):
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def main():
    data = build()
    data["data_sha256"] = digest(data)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), "probes", len(data["probes"]), "claims", len(data["claims"]))
    if data["inputs_not_present_here"]:
        print("shared cache file not present, hash not checked:", ", ".join(data["inputs_not_present_here"]))


if __name__ == "__main__":
    main()
