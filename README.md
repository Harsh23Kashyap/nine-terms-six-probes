# Nine terms, six probes

An independent study of "An Efficient Representation for Irradiance Environment Maps" by Ravi Ramamoorthi and Pat Hanrahan (SIGGRAPH 2001, https://doi.org/10.1145/383259.383317). The paper shows that the irradiance a matte surface receives from distant light is well approximated by 9 spherical-harmonic coefficients per color channel. This package reimplements that method in numpy, checks it against the numbers the paper prints, and runs one test, fixed before the run, on 6 light probes the paper did not use. A static site shows the result and lets a reader compare those probes.

## Question

On the 6 probes of Paul Debevec's Light Probe Image Gallery (https://www.pauldebevec.com/Probes/) that the paper did not use, does the share of total intensity held by the brightest 1% of solid angle (the concentration index C) rank the maximum error of the 9-term approximation?

## Finding

- Inconclusive. Spearman rho between C and the maximum error over the 6 held-out probes is 0.543, with an exact one-sided p of 0.149 (107 of 720 rank orders). The target, fixed before the run, was p of at most 0.05, which at n = 6 needs rho of at least 0.8286. The target was missed. This is not evidence that C and the error are unrelated.
- Control: the peak-to-mean ratio reaches rho 0.143 on the same 6 probes, so C ranks the error better than the control (0.543 against 0.143) without passing the test.
- Within-probe control: 2 of 6 probes have C of at least 0.3, and 1 of those 2 met the target of halving the maximum error when the brightest 1% is removed. galileo dropped 90.1% (3.33% to 0.33%). kitchen dropped 44.3% (3.14% to 1.75%), or 64.6% with the total intensity taken from the original probe; the protocol did not fix that choice, and the verdict is inconclusive under both readings.
- uffizi has the largest maximum error (3.53%) but only the fourth-highest C of the 6 (0.144), and removing its brightest 1% did not lower that error (a drop of -0.2%, so a slight rise). It accounts for 9 of the 16 squared rank differences behind rho 0.543.
- The paper's bounds on the held-out probes, channel mean: average error under 1% on 6 of 6 and maximum under 5% on 6 of 6. Per color channel: 16 of 18 averages under 1% and 18 of 18 maxima under 5%.

FINDINGS.md has the full record and CLAIMS.md maps every number to its evidence.

## What was reproduced, extended and built

- Reproduced (actual local execution, outside the tolerance written before the run): the paper's Figure 2 coefficients match on 53 of 81 values within 0.0051 (Eucalyptus Grove 27 of 27, St. Peters 26 of 27, Grace Cathedral 0 of 27). On Grace Cathedral our coefficients from the gallery's current file are 31.95 to 32.10 times the author's printed output, with all 27 signs equal. Under our normalizer, Grace Cathedral's blue-channel average error is 1.27%, against the paper's "under 1%". The paper does not define the normalizer, and the current gallery file differs from the 2001 input, so we read these as differences in setup. BASELINE_FIDELITY.md has the details.
- Extended and measured: the concentration test above, with its control and the brightest-1% removal, sealed in PROTOCOL.md before the run (locally frozen).
- Built: a static site in website/ with a probe bench. A reader picks any of the 6 held-out probes, reads its evidence sheet, compares two probes by their order on C and on maximum error, steps through the probes, and exports a comparison that website/tools/check_export.py checks against the shipped data.

## How to run

All commands run from this folder unless a step says otherwise.

1. Environment and inputs: follow environment/README.md (`uv sync --frozen`, download the 9 probe files, check their sha256 against environment/inputs.lock.json, set `PROBE_CACHE` and `PRT_TOOLKIT`).
2. Tests: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (11 tests).
3. Validator on the saved run, written to a new file so the record in results/ stays as it is: `VALIDATION_OUT="$(mktemp -d)/extension-validation.json" environment/.venv/bin/python -B validate/validate_extension.py`
4. Rerun: the sealed run command is in PROTOCOL.md under Methods. The runner refuses to start if results/extension/ exists, so a rerun goes into a copy of the sealed files; codex-tasks.json has the exact steps and the comparison against the first run.
5. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1). `SITE_BASE` sets the base path at build time.

## Evidence labels

- actual local execution: the baseline checks against the paper's numbers.
- locally frozen: PROTOCOL.md and the code were hashed on this laptop before the run (results/freeze.json), not registered anywhere public.
- separately implemented local validation: validate/validate_extension.py imports no producer code. It recomputed rho, p, the control's rho and the verdict, passed 46 of 46 checks and rejected 10 of 10 planted corruptions.
- clean rerun: the sealed run repeated in the same locked environment on the same laptop matched every compared field, with a largest float difference of 0 against a tolerance of 1e-9. Nothing here is fresh reproduced.
- locally QA checked: the site passed 42 of 42 local checks on its second run (40 of 42 on the first, fixed before the second).

## Limits

- n = 6, so the test can only detect a rank correlation of at least 0.8286.
- All 9 gallery probes come from one photographer and one capture method, and the analysis does not model that shared source.
- The error normalizer, the 128x128 grid of normals and the 4x4-block reference integral are our choices; the paper states none of them.
- Not run: the PFM recompute for 5 of the 6 held-out probes, a fresh reproduction on another machine, the paper's timing and rendering claims, and a novelty search.

## Licenses and credits

- Our code and text: MIT (LICENSE).
- Lighting inputs: Paul Debevec's Light Probe Image Gallery, copyrighted with no open license. The probes were used locally and are not in this package; only derived numbers are.
- The author's reference code prefilter.c has no stated license, so it is not included; the code here is a reimplementation from the paper's equations.
- DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md list every source, tool and credit.

Built by Harsh Kashyap.

An independent study of "An Efficient Representation for Irradiance Environment Maps"; not affiliated with or endorsed by its authors.
