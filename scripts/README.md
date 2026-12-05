# scripts

- `run_extension.py`: the sealed run on the 6 held-out probes (PROTOCOL.md, Methods). It checks the seal and every input hash and refuses to start if results/extension/ exists.
- `run_baseline.py`: the baseline checks T1, T2 and T3 of BASELINE_FIDELITY.md on the paper's 3 probes.
- `dev_check.py`: the discriminating-power check on the 3 development probes, run before the seal.
- `with_receipt.py`: runs one command and keeps a gzip receipt: `python scripts/with_receipt.py <receipt.json.gz> -- <command ...>`.
- `common.py`: the package root, the toolkit path (`PRT_TOOLKIT`) and the probe cache path (`PROBE_CACHE`).

The exact run command is in PROTOCOL.md under Methods. All five files are sealed by results/freeze.json.
