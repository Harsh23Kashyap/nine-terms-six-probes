# Baseline fidelity

Reported, Ours and Tolerance were written on 2026-12-01 before the baseline ran. Verdict was added after the run.

## Reported

- R1. The author's printed Grace Cathedral output at the end of prefilter.c on the project page: 9 coefficients x 3 colors = 27 values at 6 decimals, from `prefilter -swap grace_probe.float 1000`. The file has no license, so the values stay in `private/third_party/prefilter_printed_grace.json`; public files report only our difference from them.
- R2. Figure 2, page 3: 81 values (9 coefficients x 3 colors x 3 probes) at 2 decimals, transcribed in `tests/fixtures/figure2.json`. Per the comment in prefilter.c, Figure 2 equals the program output times 10 for Grace Cathedral and divided by 10 for Eucalyptus Grove (rnl_probe) and St. Peters Basilica. The paper does not state this scaling.
- R3. Section 3.1, page 3: for the paper's environment maps "the average error is under 1%, and the maximum pixel error is under 5%", with error measured "as a fraction of the total intensity of the illumination". No normalizer equation, resolution or per-probe number is given.

## Ours

- Input: the gallery's `.pfm` files (grace_probe 1000x1000, rnl_probe 900x900, stpeters_probe 1500x1500), which have the widths the author passed to prefilter.c. The author read the `.float` files. The gallery page was updated 10/9/04, so whether the pixels match the 2001 inputs is unknown; R1 is the check. sha256 values are in `environment/inputs.lock.json`.
- Code: our numpy reimplementation of Eq. 3, Eq. 10 and Eq. 13 (`src/shirr.py`), float64. Angular mapping from the Figure 3 caption (center +Z, rim -Z, theta linear in radius, phi the image polar angle), pixel index without a half-pixel offset and solid angle (2 pi / w)^2 sin(theta)/theta, the same conventions as the author's code. PFM rows are flipped to top-to-bottom order, as the PFM format stores rows bottom to top.
- Error measure for R3 (fixed now): irradiance at the normals of a 128x128 angular map (the paper's Figure 3 used 256x256), 9-term formula (Eq. 13) against a brute-force integral of L max(n.w, 0) over the probe aggregated into 4x4 pixel blocks (summed L dOmega, solid-angle-weighted mean direction). Error = |E9 - Eref| / T, with T the sum of L dOmega over the whole probe (the total intensity). Average = solid-angle-weighted mean over normals; maximum = largest value over normals. Primary signal is the mean of the 3 color channels; per-channel values are also reported.

## Tolerance

- T1 (R1): all 27 Grace Cathedral values within 2e-5 absolute of the printed output. The printed values are rounded to 1e-6 and the C code accumulates in single precision.
- T2 (R2): all 81 scaled values within 0.0051 absolute of Figure 2 (half a unit in the printed second decimal, plus 1e-4 for float rounding).
- T3 (R3): on each of the 3 probes, average error under 0.01 and maximum error under 0.05 of the total intensity, for the channel mean and for each color channel.
- Decision rule: if T2 passes and T1 fails, Figure 2 (the paper's own check) governs and the T1 gap is reported as an input-file difference. If T2 fails, the pipeline is checked once against the PFM row order and the sign conventions, the check is recorded in `results/exposure-ledger.md`, and a remaining miss is reported as a discrepancy and blocks the seal. If T3 fails while T2 passes, the normalizer choice is reported as the discrepancy and the extension is redesigned before the seal.

## Verdict

Run on 2026-12-01: `results/baseline/fidelity.json`, `results/baseline/coefficients.json`, receipt `results/baseline/receipt-run_baseline.json.gz`. Label: actual local execution. Outside tolerance on all three checks.

- T1: 0 of 27 values within 2e-5. Our Grace Cathedral coefficients are 31.95 to 32.10 times the printed ones (27 of 27 ratios in that range, all signs equal). The gallery's grace_probe.pfm is therefore about 32 times brighter than the file the author ran in 2001, and the 0.5% spread of the ratio means it is not a pure rescale either.
- T2: 53 of 81 values within 0.0051. Eucalyptus Grove 27 of 27 (largest gap 0.0048). St. Peters 26 of 27: L22 green is -0.032 against -.06 printed while red and blue match; a mapping or basis error would move all three channels, so the cause is the input file or the printed table, and we cannot tell which. Grace Cathedral 0 of 27, all from the brightness factor above.
- T3: Eucalyptus Grove and St. Peters pass in every channel. Grace Cathedral passes for the channel mean (average 0.89%, maximum 3.38%) and for the maximum in every channel (largest 4.16%, blue), but its blue-channel average is 1.27%, above the paper's "under 1%", and its blue 9-term irradiance dips below zero (minimum -0.0045 of the total intensity).

Pipeline check (the one pass the decision rule allows, logged in `results/exposure-ledger.md`): row order and signs are right, since Eucalyptus Grove matches 27 of 27 and every Grace sign matches. No code changed after the run.

Discrepancy decision. The rule above said a remaining T2 miss blocks the seal. The plan (section 5.4) instead allows an out-of-tolerance baseline to become the finding before the seal, and the package standard says the plan wins; this conflict is reported here, not hidden. We take the plan's option:

1. The Grace brightness factor, the St. Peters L22 green value and the Grace blue-channel average are recorded as baseline discrepancies and carried into the findings as differences in input files and in an undefined normalizer, not as errors in the paper.
2. The extension uses only scale-free quantities (errors divided by total intensity, rank correlations), which a constant brightness factor cannot change.
3. The primary signal stays the channel mean, as fixed in "Ours" before the run.

Because one number above sits outside a published figure under our normalizer, `LOCAL_STATUS.json` sets `sensitive_finding` for Harsh's review.
