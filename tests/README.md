# tests

`test_shirr.py` holds 11 tests: closed-form lighting cases, PFM row order, the concentration and removal, the exact Spearman test, the runner's refusal rules, the decision rule and the held-out input lock. `fixtures/figure2.json` holds the 81 coefficients printed in the paper's Figure 2 (RGB, 2 decimals) and the x10 and /10 scaling that the author's prefilter.c states; scripts/run_baseline.py reads it.

Run from the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`. Expected: 11 passed. The tests are sealed by results/freeze.json.
