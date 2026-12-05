# Exposure ledger

What any agent saw before the seal. Dates are 2026-12-01.

## Development slice (the paper's 3 probes: grace, rnl, stpeters)

- Decoded and used for the baseline and the discriminating-power check. Seen: the 27 coefficients of each probe (`results/baseline/coefficients.json`), the T1, T2 and T3 results (`results/baseline/fidelity.json`), and for the channel mean: average error 0.89%, 0.39%, 0.55%; maximum error 3.38%, 1.36%, 2.12%; concentration index 0.442, 0.232, 0.524; peak-to-mean ratio 784, 148, 3050; maximum error with the brightest 1% removed 2.05%, 0.93%, 0.44% (`results/dev/discriminating-power.json`).
- On these 3 probes the concentration index and the maximum error disagree on order (Spearman rho 0.5 at n = 3), and removing the brightest 1% cut the maximum error by 39% (grace) and 79% (stpeters), the two probes with C of at least 0.3. The hypothesis, thresholds and cohort rule were not changed after seeing this.
- Pipeline check after the baseline missed T1 and T2: PFM row order and signs were reviewed against the Eucalyptus Grove match (27 of 27). Nothing was changed.

## Evaluation cohort (beach, building, campus, galileo, kitchen, uffizi)

- Sizes read by HTTP HEAD, files downloaded into the shared cache and hashed with sha256 so the seal can pin them (`environment/inputs.lock.json`). The bytes were never decoded, opened as images or passed to any statistic before the seal.

## Changes made before the seal

- `tests/test_shirr.py`: the concentration test used an all-zero image after removal (division by zero); it now adds a dim background. Not data-driven.
- `scripts/run_extension.py`: the cut-off moved from rho of at least 0.829 to an exact one-sided p of at most 0.05 (rho of at least 0.8286 at n = 6), because 0.828571 is the attainable critical value. The edit ran in the same step in which the development output was first printed; it follows from the exact distribution, and no n = 3 result can reach any cut-off. The mechanism part now needs at least 2 held-out probes with C of at least 0.3, else it is inconclusive.
