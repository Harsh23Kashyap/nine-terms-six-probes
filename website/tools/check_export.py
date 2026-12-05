"""Check a probe-comparison export from the bench against the shipped data.json, claims.json and the per-probe results.

Usage: python3 website/tools/check_export.py <export.json>
Exit 0 when every field checks out, 1 otherwise.
"""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)
C_FLOOR = 0.3


def load(path):
    with open(path) as f:
        return json.load(f)


def digest(data):
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def check(export):
    problems = []
    need = ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "kind", "probes", "orders_agree", "claims")
    missing = [k for k in need if k not in export]
    if missing:
        return [f"missing fields: {', '.join(missing)}"]
    if export["schema"] != 1 or export["kind"] != "held-out probe comparison":
        problems.append("unexpected schema or kind")

    data_path = next((p for p in (os.path.join(SITE, "dist", "data.json"), os.path.join(SITE, "public", "data.json")) if os.path.exists(p)), None)
    if not data_path:
        return problems + ["no data.json found in website/dist or website/public"]
    data = load(data_path)
    if digest(data) != data["data_sha256"]:
        problems.append(f"{os.path.relpath(data_path, PKG)} body does not match its own data_sha256")
    if export["data_sha256"] != data["data_sha256"] or export["package_version"] != data["package_version"]:
        problems.append("export provenance does not match the shipped data.json")

    claims = {c["id"]: c for c in load(os.path.join(PKG, "claims.json"))["claims"]}
    exported_ids = [c.get("id") for c in export["claims"]]
    if sorted(exported_ids) != sorted(export["claim_ids"]):
        problems.append("claim_ids and the exported claims differ")
    for c in export["claims"]:
        src = claims.get(c.get("id"))
        if not src:
            problems.append(f"claim {c.get('id')} is not in claims.json")
        elif c.get("text") != src["text"] or c.get("label") != src["label"]:
            problems.append(f"claim {c['id']} text or label differs from claims.json")

    per_probe = load(os.path.join(PKG, "results", "extension", "per_probe.json"))
    rank = lambda key: {k: i + 1 for i, k in enumerate(sorted(per_probe, key=lambda n: -per_probe[n][key]))}
    rank_c, rank_e = rank("concentration_1pct"), rank("maximum")
    probes = export["probes"]
    if len(probes) != 2 or probes[0].get("name") == probes[1].get("name"):
        return problems + ["an export compares exactly two different probes"]
    for p in probes:
        name = p.get("name")
        if name not in per_probe:
            problems.append(f"{name} is not a held-out probe")
            continue
        if p.get("rank_c") != rank_c[name] or p.get("rank_error") != rank_e[name]:
            problems.append(f"{name}: exported orders differ from results/extension/per_probe.json")
        if p.get("c_at_least_floor") != (per_probe[name]["concentration_1pct"] >= C_FLOOR):
            problems.append(f"{name}: C floor flag differs from the results")
        for cid in p.get("claim_ids", []):
            if cid not in export["claim_ids"] or name not in claims.get(cid, {}).get("text", ""):
                problems.append(f"{name}: claim {cid} is not exported or does not name the probe")
    if not problems:
        a, b = probes
        agree = (rank_c[a["name"]] - rank_c[b["name"]]) * (rank_e[a["name"]] - rank_e[b["name"]]) > 0
        if export["orders_agree"] is not agree:
            problems.append("orders_agree does not match the results")
    return problems


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    problems = check(load(sys.argv[1]))
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
