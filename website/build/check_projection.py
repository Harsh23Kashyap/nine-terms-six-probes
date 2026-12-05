"""Compare every field in dist/data.json back to claims.json and results/, and every number in the page's own copy back to the claims.

Exit 1 on any difference.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data  # noqa: E402

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = project_data.PKG
DIST = os.path.join(SITE, "dist", "data.json")
# Same number pattern as the toolkit's claims scan, so both checks agree on what counts as a shown number.
NUMBER = re.compile(r"(?<![\w.#-])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(%)?(?![\w-])")
STRING = re.compile(r'"((?:[^"\\\n]|\\.)*)"|`((?:[^`\\]|\\.)*)`')


def tokens(text):
    return {f"{m.group(1).replace(',', '')}.{m.group(2)}" if m.group(2) else m.group(1).replace(",", "") for m in NUMBER.finditer(text)}


def template_text():
    """Visible copy the page adds: string literals in src/*.ts (URLs and ${...} removed) and the static HTML text."""
    out = []
    for name in ("copy.ts", "main.ts"):
        src = open(os.path.join(SITE, "src", name), encoding="utf-8").read()
        for m in STRING.finditer(src):
            literal = m.group(1) if m.group(1) is not None else m.group(2)
            if re.fullmatch(r"\([a-z-]+:[^()]*\)", literal):  # a media query, never shown
                continue
            literal = re.sub(r"\$\{[^}]*\}", " ", literal)
            out.append((name, re.sub(r"https?://\S+", " ", literal)))
    for name in ("index.html", "404.html"):
        raw = open(os.path.join(SITE, name), encoding="utf-8").read()
        raw = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", raw)
        out.append((name, html.unescape(re.sub(r"<[^>]+>", " ", raw))))
    return out


def main():
    data = json.load(open(DIST))
    problems = []
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    if [c["id"] for c in data["claims"]] != [c["id"] for c in claims]:
        problems.append("claim ids or order differ from claims.json")
    by_id = {c["id"]: c for c in claims}
    for c in data["claims"]:
        src = by_id.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
            continue
        for key in ("text", "label", "evidence", "display_values"):
            if src[key] != c[key]:
                problems.append(f"claim {c['id']} {key} differs from claims.json")
    fresh = project_data.build()
    for key in ("probes", "cohort_claim_ids", "verdict", "schema", "package_version", "inputs_hash_checked", "inputs_not_present_here"):
        if data.get(key) != fresh[key]:
            problems.append(f"{key} differs from a fresh projection of results/")
    if data.get("data_sha256") != project_data.digest(data):
        problems.append("data_sha256 does not match the file body")

    backed = set()
    for c in claims:
        for v in c["display_values"]:
            backed |= tokens(str(v))
    allow_path = os.path.join(SITE, "claims-allow.txt")
    allowed = {line.split("#")[0].strip() for line in open(allow_path) if line.split("#")[0].strip()} if os.path.exists(allow_path) else set()
    for name, text in template_text():
        for tok in sorted(tokens(text) - backed - allowed):
            problems.append(f"{name}: number {tok} in template text is not a claims.json display value or allowed")
    for p in data["probes"]:
        for c in claims:
            if re.search(rf"\b{re.escape(p['name'])}\b", c["text"]) and c["id"] not in p["claim_ids"]:
                problems.append(f"claim {c['id']} names {p['name']} but the bench does not attach it to that probe")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['claims'])} claims, {len(data['probes'])} probes)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
