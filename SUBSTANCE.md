# Substance

## What an expert learns

On 6 gallery probes the paper did not use, the 9-term irradiance error stays under the paper's 1% average and 5% maximum for the channel mean on 6 of 6, but the energy share of the brightest 1% of directions ranks the maximum error only weakly (rho 0.543, p 0.149), mostly because the probe with the largest error, uffizi at 3.53%, has a low share (0.144) and its error barely moves when that 1% is removed (a drop of -0.2%).

## Strongest objection

Six probes from one photographer and one capture method can only show a rank correlation of at least 0.8286, so an inconclusive result here says little in either direction, and the normalizer that turns errors into percentages is ours: the paper gives no equation for it, and on kitchen the mechanism check changes from a miss (44.3%) to a pass (64.6%) depending on whether the total intensity is taken before or after the removal.

## Auditor verdict

Accept, not thin. The test was fixed and sealed before any held-out probe was decoded, the primary is reported as inconclusive with its denominator (107 of 720 rank orders) and the target it missed, a separately written validator and a clean rerun agree with the run, and the strongest objection above is stated on the site and in the findings. I recomputed rho 0.543, p 0.149, the control rho 0.143, the mechanism set and the C9 ratio range from the result files and they match. The one error the audit found, the direction of the change in claim C7, is fixed: claims.json, CLAIMS.md, the page data and the QA export now say that removing uffizi's brightest 1% did not lower its error (a drop of -0.2%, so a slight rise). On 2 Dec I checked that sentence again against results/extension/per_probe.json (3.529% before the removal, 3.538% after) and on the rendered page.
