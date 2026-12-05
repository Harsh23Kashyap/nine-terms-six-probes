# Ideas

Quick depth (Harsh, 1 Dec): at least 2 candidates, no literature search.

## Candidates

1. Concentration and the maximum error (chosen). The paper puts its 9% worst case on one directional light. Measure, on the 6 gallery probes the paper did not use, whether the 9-term maximum error follows the share of total intensity held by the brightest 1% of solid angle, and whether removing that 1% lowers the error.
2. One more band. A3 is 0, so adding the 9 band-4 coefficients (18 stored values in all) is the next step up. For one directional light our calculation from the Eq. 9 values gives a maximum error of 0.09375 of the intensity with bands 0 to 2 and 0.05859 with bands 0 to 4, both at 90 degrees from the light. Measure the same ratio on real probes.
3. Normalizer sensitivity. Report the same errors under 3 normalizers (total intensity, the largest irradiance value, per-pixel relative error) to show how much the "under 1% average, under 5% maximum" statement depends on an undefined denominator.
4. Negative irradiance. The 9-term formula goes below zero facing away from a bright source: for one directional light the minimum is -0.0396 of the intensity at 122 degrees from the light (our calculation). Count how many orientations go negative on each probe.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Basri and Jacobs, "Lambertian reflectance and linear subspaces" (ICCV 2001), reference [2] of the paper, which derives the same 9-dimensional approximation and the 3% average bound. Candidates 2 and 4 follow directly from the Eq. 9 kernel values, so they are treated as secondary measures, not claims of novelty.

## Chosen hypothesis

Candidate 1. If the 9-term maximum error on natural lighting comes from compact bright sources (the directional-light case behind the 9% bound), then across the 6 held-out probes:

- the concentration index C (share of total intensity inside the brightest 1% of solid angle, computed from the lighting alone) ranks the maximum error, with an exact one-sided Spearman p of at most 0.05 at n = 6, which needs rho of at least 0.8286, and ranks it at least as well as the peak-to-mean radiance ratio, a statistic from the same pixels that ignores how much energy the bright pixels hold;
- setting the brightest 1% of solid angle to the mean radiance of the remaining pixels cuts the maximum error by at least half on every held-out probe with C of at least 0.3.

If compact sources are not the reason, rho falls below 0.8286 or the peak-to-mean ratio ranks the error better, and removing the brightest 1% leaves the error within 0.25 percentage points of its value. The two outcomes give different numbers on the same 6 probes.
