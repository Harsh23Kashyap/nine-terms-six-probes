# Feasibility

Checked 2026-12-01 on an Apple laptop (arm64, macOS, CPU only).

## Tools

| Tool | Version | Source |
|---|---|---|
| uv | 0.11.31 | Homebrew |
| Python | 3.12.13 | interpreter chosen by uv for `requires-python = "==3.12.*"` |
| numpy | 2.3.5 | PyPI wheel, pinned in `environment/uv.lock` |
| pytest | 8.4.2 | PyPI wheel, pinned in `environment/uv.lock` |
| curl | system | downloads of the probe files |

No third-party code runs. The author's prefilter.c stays in `private/third_party/` and was never compiled or run; `src/shirr.py` reimplements Eq. 3, 10 and 13 from the paper.

## Install commands used

```
cd environment
UV_CACHE_DIR=<repo>/cache/uv uv lock
UV_CACHE_DIR=<repo>/cache/uv uv sync --frozen
```

Lockfiles: `environment/pyproject.toml`, `environment/uv.lock` (log in `environment/uv-lock.log`).

## Pinned inputs

`environment/inputs.lock.json` lists URL, byte size and sha256 for the 3 development probes and the 6 held-out probes, all `.pfm` files from https://www.pauldebevec.com/Probes/ (page "Updated 10/9/04", fetched 2026-12-01). They live in the shared cache at `cache/datasets/debevec-light-probes/` (107 MB in all), outside the package, because the images are copyrighted ("Images Copyright © 1998, 1999 Paul Debevec") with no open license: local use only, never redistributed, and public files carry derived numbers only.

## Preflight

- Unit tests: `environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests` printed `11 passed`. They cover the 9.375% single-light bound, uniform light, PFM row order, the concentration index, the exact Spearman distribution, the decision rule, and the runner's refusals (no seal, changed sealed file, existing results).
- Baseline: `scripts/run_baseline.py` used 10.1 s of CPU (3 min wall clock, most of it waiting for the shared heavy-job lock).
- Discriminating-power check: `scripts/dev_check.py` used 72 s of CPU (1 min 44 s wall clock).
- Both ran through `python3 -m prt heavy` with a gzip receipt from `scripts/with_receipt.py`, under the normal shell environment, with no network access needed. The extension command in PROTOCOL.md clears the environment with `env -i`.
- Disk: results under 1 MB; the `.venv` (excluded from manifests) and the shared cache hold the rest.
