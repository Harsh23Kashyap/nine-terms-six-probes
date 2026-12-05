# Protocol: light concentration and the 9-term irradiance error

## Status at registration

UNRUN; locally frozen. Sealed on 2026-12-01 by `results/freeze.json`, which holds the sha256 of this file, the code, the tests, the fixture and the lockfiles. Locally frozen means hashed on this laptop, not pre-registered anywhere public.

## Question

Ramamoorthi and Hanrahan (SIGGRAPH 2001) put the 9% worst case of their 9-coefficient irradiance approximation on the order-2 approximation of the clamped cosine, the case one directional light excites fully, and report under 1% average and under 5% maximum error on 3 probes. On the 6 gallery probes the paper did not use, does the maximum error follow how much of the light's energy sits in a few bright directions?

## Hypothesis

If compact bright sources drive the 9-term maximum error, then on the 6 held-out probes (a) the concentration index C ranks the maximum error with an exact one-sided Spearman p of at most 0.05, and at least as well as the peak-to-mean ratio does, and (b) removing the brightest 1% of solid angle cuts the maximum error by at least half on every held-out probe with C of at least 0.3. If they do not, rho stays below 0.8286 and the removal moves the error by at most 0.25 percentage points. What this is not: a test of the timing claims, of rendering quality, or of the per-channel errors.

## Data

The 6 held-out angular-map probes from https://www.pauldebevec.com/Probes/, with URL, byte size and sha256 in `environment/inputs.lock.json`: beach, building, campus, kitchen (4,915,221 bytes each), galileo (12,000,023) and uffizi (27,000,023). Copyright Paul Debevec, public download, no open license: local use only, no redistribution, public files carry derived numbers only. The runner refuses to start if any hash differs.

## Evaluation cohort

- Rule: every angular-map `.pfm` probe linked from the gallery page as fetched on 2026-12-01 that the paper did not use. That gives n = 6, all included, no exclusions.
- Development slice, used before the seal: the paper's 3 probes (grace, rnl, stpeters), for the baseline and the discriminating-power check. They are not part of the cohort. What was seen is in `results/exposure-ledger.md`.
- Precision floor: the exact one-sided Spearman test must still reach p of at most 0.05 with two neighbouring pairs swapped in the ranking. At n = 5 two swaps give rho 0.8 and p 0.0667, which fails; at n = 6 they give rho 0.8857 and p 0.0167. So 6 is the smallest cohort that clears the floor, and it is also every probe the rule admits.

## Methods

Fixed parameters for every probe, all in `src/shirr.py`:

- Read the PFM and flip its rows to top-to-bottom order. Signal: the mean of the 3 color channels.
- 9 coefficients by Eq. 10 over every pixel inside the unit disk of the angular map, with solid angle (2 pi / w)^2 sin(theta)/theta.
- 9-term irradiance by Eq. 13 at the normals of a 128x128 angular map.
- Reference irradiance: the sum of L dOmega times max(n.w, 0) over 4x4 pixel blocks (summed L dOmega, solid-angle-weighted mean direction).
- Error |E9 - Eref| / T, with T the sum of L dOmega over the probe. Average: solid-angle-weighted mean over normals. Maximum: largest value over normals.
- Concentration index C: the share of T held by the brightest pixels (channel mean) that together cover 1% of the probe's solid angle.
- Peak-to-mean ratio: the brightest pixel over the solid-angle-weighted mean radiance.
- Removal: the same brightest 1% set to the solid-angle-weighted mean radiance of the other pixels, then the maximum error measured again.

Run command (not yet run):

```
cd <repo>/toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/with_receipt.py <pkg>/results/receipt-run_extension.json.gz -- /usr/bin/env -i PATH=/usr/bin:/bin <pkg>/environment/.venv/bin/python scripts/run_extension.py
```

`scripts/run_extension.py` checks the seal, refuses to run if `results/extension/` exists, checks every input hash, writes in exclusive mode, appends progress to `results/extension/progress.jsonl` and writes `results/extension-run.json` at the end.

## Control

- Competing predictor: the peak-to-mean ratio. It comes from the same pixels as C and costs the same, but it measures how bright the brightest pixel is, not how much of the energy the bright region holds. If energy share is the mechanism, C must rank the maximum error at least as well.
- Within-probe control for the mechanism check: each held-out probe against itself with its brightest 1% removed.

## Primary endpoint

Spearman rho between C and the maximum error (channel mean) across the 6 held-out probes, with its exact one-sided p over all 720 rank orders. Target: p of at most 0.05 (rho of at least 0.8286) and rho for C at least rho for the peak-to-mean ratio.

## Analysis plan

- Independent unit: the probe (a separate capture of a separate place). All 9 gallery probes share one photographer and capture method; the analysis does not model that shared source and reports it as a limitation.
- Clustering: none beyond that shared source.
- Minimum detectable effect and sample size: at n = 6 the smallest rho that can reach p of at most 0.05 is 0.8286. Weaker associations cannot be detected with this gallery and are reported as inconclusive, never as absent.
- Discordant-pair floor: the mechanism check is a paired before-and-after comparison within each probe. It counts only if at least 2 held-out probes have C of at least 0.3; with fewer it is inconclusive.
- Equivalence margin for a tie: a removal that moves the maximum error by at most 0.25 percentage points counts as no effect. The development check found that the reference and normal resolution move the maximum error by at most 0.049 points, under this margin.
- Method: exact permutation distribution of Spearman's rho; no seeds, since every step is deterministic. Ties in rank are broken by the stable sort order of the probe names.
- Verdict, computed by `decide()` in `scripts/run_extension.py`: supported if p is at most 0.05, rho for C is at least rho for the peak-to-mean ratio, and every probe with C of at least 0.3 (at least 2 of them) drops by at least half; not supported if p is above 0.05 and every such probe moves by at most 0.25 points; inconclusive otherwise.

## Secondary measures

Descriptive only, no tests: per-probe average and maximum errors for the channel mean and for each color channel; how many of the 6 probes meet the paper's "average under 1%" and "maximum under 5%"; the lowest 9-term irradiance as a fraction of T (negative values mean the formula predicts negative light); the drop fraction for every probe, including those with C under 0.3.

## Costs

Development check: 72 s of CPU for 3 probes at 4 error evaluations each. The extension does 2 evaluations per probe on 6 probes; we estimate under 2 minutes of CPU (an estimate, not a timing). Inputs: 58.7 MB of held-out probes, already in the shared cache. Outputs: under 1 MB.

## Rerun tolerance

Deterministic float64 numpy on one machine. A clean rerun in a fresh environment must match every float within 1e-9 absolute (BLAS summation order can differ between builds) and the verdict, the rank orders and the counts exactly. Timestamps in `progress.jsonl` are excluded.

## Failure handling

- Seal mismatch or an existing `results/extension/`: the runner refuses (exit 2) and writes nothing.
- Input hash mismatch: the runner refuses (exit 3); the partial directory and its progress log stay as the record.
- A crash mid-run keeps `results/extension/` and its progress log. Any rerun after a failure or a code fix needs a dated `AMENDMENT-<n>.md` and a new run directory; first outputs are never edited or deleted.

## Validation scope

A different agent writes `validate/` from the raw outputs (`results/extension/per_probe.json`), this protocol and the paper's metric wording, importing no producer module. It recomputes rho, p and the verdict from the per-probe numbers, recomputes C and the maximum error for at least 1 held-out probe from its PFM file, and must reject planted corruptions: two probes' maximum errors swapped, a verdict flipped, a probe dropped.

## Unrun

- The extension itself (command under Methods).
- Separate validation, clean rerun, findings and claims.
- The paper's timing claims and its rendering; per-channel hypothesis tests; any probe outside the gallery.
