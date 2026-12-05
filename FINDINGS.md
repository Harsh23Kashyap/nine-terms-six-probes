# Findings

Package state: prospective extension. Paper: Ravi Ramamoorthi and Pat Hanrahan, "An Efficient Representation for Irradiance Environment Maps", SIGGRAPH 2001 (https://doi.org/10.1145/383259.383317). Lighting inputs: the angular-map probes of Paul Debevec's Light Probe Image Gallery (https://www.pauldebevec.com/Probes/), used locally and not redistributed. Nothing here is labelled fresh reproduced: the clean rerun reused the same locked environment on the same laptop.

## Primary result: inconclusive

Question: on the 6 gallery probes the paper did not use, does the share of light energy held by the brightest 1% of solid angle (the concentration index C) rank the maximum error of the 9-term irradiance approximation?

- Spearman rho between C and the maximum error (mean of the 3 color channels) over the 6 held-out probes is 0.543. The exact one-sided p is 0.149: 107 of the 720 rank orders are at least as extreme.
- The target, fixed before the run, was p of at most 0.05. At n = 6 that needs rho of at least 0.8286, so the target was missed.
- At n = 6 any rank correlation under 0.8286 fails that test. The result is inconclusive. It is not evidence that C and the error are unrelated.
- The sealed runner's `decide()` returned inconclusive: p is above 0.05, and both probes with C of at least 0.3 moved by more than the 0.25-point no-effect margin, so "not supported" does not apply either.
- Label: separately implemented local validation. A validator that imports no producer code recomputed rho, p, the control's rho and the verdict from the per-probe file. All four match the run's decision file to 1e-12. It passed 46 of 46 checks and rejected 10 of 10 planted corruptions. A clean rerun in the same locked environment matched every compared field, with a largest float difference of 0 against a tolerance of 1e-9.

## Control

- Competing predictor, the peak-to-mean ratio (brightest pixel over mean radiance): rho 0.143 with the maximum error over the same 6 probes. C ranks the error better than the control (0.543 against 0.143), which meets the second half of the target. The first half, p of at most 0.05, failed.
- Within-probe control: each probe against itself with its brightest 1% of solid angle set to the mean radiance of the other pixels. 2 of 6 probes have C of at least 0.3, which meets the floor of 2.
  - galileo (C 0.549): maximum error 3.33% before, 0.33% after, a 90.1% drop (3.00 points).
  - kitchen (C 0.371): 3.14% before, 1.75% after, a 44.3% drop (1.39 points), short of the 50% target.
  - 1 of 2 probes met the mechanism target.
- On the 4 probes with C under 0.3 the same removal moved the maximum error by 0.008 to 0.190 points, with drops of beach 14.4%, building 7.0%, campus 4.9% and uffizi -0.2% (a slight rise).

## What failed

- The primary target: rho 0.543 against the 0.8286 it needed.
- The mechanism target on kitchen: 44.3% against 50%. This number depends on a choice the protocol did not spell out. The runner divides the error by the total intensity T of the probe after the removal. With T from the original probe, the separate validator gets a kitchen maximum of 1.11% after removal, a 64.6% drop (2.03 points), which would meet the target. The verdict is inconclusive under both readings, because p is 0.149 either way.
- The probe with the largest maximum error, uffizi (3.53%), has only the fourth-highest C of the 6 (0.144), and removing its brightest 1% did not lower that error: the drop was -0.2%, so the error rose slightly. Its brightest 1% does not drive its maximum error. uffizi alone accounts for 9 of the 16 squared rank differences behind rho 0.543.

## Baseline discrepancies: differences in setup

Before the extension, the pipeline was checked against the paper's own numbers on its 3 probes (label: actual local execution). It finished outside the tolerance written before that run on all 3 checks. We read each one as a difference in input file or normalizer, not as an error in the paper.

- The author's printed Grace Cathedral coefficients (at the end of prefilter.c on the project page): 0 of 27 within 2e-5. Our coefficients are 31.95 to 32.10 times the printed ones, with all 27 signs equal. The gallery's current grace_probe.pfm (gallery page updated 10/9/04) looks about 32 times brighter than the file the author ran in 2001, and the 0.5% spread in that ratio means it is not a pure rescale.
- The paper's Figure 2: 53 of 81 values within 0.0051. Eucalyptus Grove 27 of 27, St. Peters 26 of 27 (L22 green is -0.032 against -.06 printed, while red and blue match), Grace Cathedral 0 of 27, all from the brightness factor above. Figure 2 equals the program output only after a x10 or /10 scaling that a comment in prefilter.c states and the paper does not.
- The paper's "average error is under 1%, and the maximum pixel error is under 5%": Eucalyptus Grove and St. Peters pass in every channel. Grace Cathedral passes for the channel mean (average 0.89%, maximum 3.38%), but its blue-channel average is 1.27%, and its blue 9-term irradiance dips below zero (minimum -0.0045 of the total intensity). The paper measures error "as a fraction of the total intensity of the illumination" and gives no equation, resolution or per-probe number, so the 1.27% belongs to our normalizer and our input file.

The extension uses only errors divided by total intensity and rank correlations, which a constant brightness factor cannot change.

## Secondary measures (descriptive, no tests)

Label: clean rerun.

- The paper's bounds on the 6 held-out probes, channel mean: average under 1% on 6 of 6 (highest galileo, 0.996%), maximum under 5% on 6 of 6 (highest uffizi, 3.53%).
- Per color channel: 16 of 18 averages under 1% (galileo blue 1.09% and kitchen blue 1.05% are over) and 18 of 18 maxima under 5% (largest galileo blue, 3.63%).
- The lowest 9-term irradiance is positive on 18 of 18 channels (smallest 0.00088 of T, building blue). No held-out probe shows the negative irradiance seen on Grace Cathedral blue.

## Limits

- n = 6. With this gallery the test can only detect a rank correlation of at least 0.8286. Anything weaker reads as inconclusive.
- All 9 gallery probes come from one photographer and one capture method. The analysis treats each probe as independent and does not model that shared source.
- The error normalizer, the 128x128 grid of normals and the 4x4-block reference integral are our choices, fixed before the runs; the paper states none of them. The development check found that the reference and normal resolution move the maximum error by at most 0.049 points.
- The 1% cut allows two rules, with or without the pixel that crosses 1%. On kitchen they differ by 0.00020 in C. The run uses the rule that includes the crossing pixel.
- The inputs are the gallery's current PFM files. For Grace Cathedral these differ from the author's 2001 input.
- Locally frozen means the protocol was hashed on this laptop before the run, not registered anywhere public.
- The hypothesis was not checked for novelty. The closest paper met in the reading is Basri and Jacobs, "Lambertian reflectance and linear subspaces" (ICCV 2001).

## Unrun

- Recomputing C and the maximum error from the PFM file for 5 of the 6 held-out probes; only kitchen was recomputed. Command for one of them: `cd <pkg> && environment/.venv/bin/python -B -c "import sys, json; sys.path.insert(0, 'validate'); import validate_extension as v; print(json.dumps(v.recompute_from_pfm('galileo')))"`
- A fresh reproduction on another machine or in a newly built environment.
- The paper's timing claims, its rendering results, per-channel hypothesis tests, and any probe outside the gallery.
- A novelty search for the hypothesis.

## Records

- Run: results/extension-run.json, results/extension/per_probe.json, results/extension/decision.json; receipt time 25.88 s.
- Validation: results/extension-validation.json.
- Clean rerun: results/rerun.json; receipt time 24.59 s, 11 of 11 tests passed.
- Baseline: BASELINE_FIDELITY.md, results/baseline/fidelity.json.
- Protocol: PROTOCOL.md, sealed by results/freeze.json.
