# Gap: An Efficient Representation for Irradiance Environment Maps

Paper: Ramamoorthi and Hanrahan, SIGGRAPH 2001, DOI 10.1145/383259.383317. Quick depth, written 2026-12-01.

## Demonstrated

- Claim: the irradiance of a diffuse (Lambertian) surface under distant lighting is well approximated by 9 spherical-harmonic lighting coefficients (bands l = 0, 1, 2), because the clamped-cosine coefficients fall off fast: A0 = 3.141593, A1 = 2.094395, A2 = 0.785398, A3 = 0, A4 = -0.130900 (Eq. 9, written there with hats).
- Data: 3 HDR light probes from Paul Debevec's gallery (Grace Cathedral, Eucalyptus Grove, St. Peters Basilica). Figure 2 prints the 9 RGB coefficients of each, 81 values at 2 decimals, offered "for checking the correctness of implementations". Figure 3 compares 256x256 irradiance maps from standard prefiltering and from the 9 coefficients, for 2 of the 3 probes, by eye only.
- Error statements (Section 3.1): the maximum error for any pixel, "as a fraction of the total intensity of the illumination", is 9% in the worst case, from the order-2 approximation of the clamped cosine; the average error over orientations is under 3% for any physical lighting (credited to Basri and Jacobs); for the 3 example probes the average error is under 1% and the maximum pixel error under 5%. No equation defines the error and no per-probe number is printed.
- Assumptions: Lambertian reflection, distant lighting, no cast shadows, no near-field light (Section 2).

## Reproducible here

- Eq. 10 prefiltering of the 3 public probe files in numpy on a CPU, in seconds: the 81 Figure 2 values, and the author's printed Grace Cathedral output at 6 decimals (shown at the end of prefilter.c on the project page).
- Eq. 13 rendering against a brute-force hemispherical integral, so the average and maximum errors can be measured once the normalizer is fixed. We fix it to the total intensity, the integral of L over the sphere. With that choice a single directional light gives a maximum error of 0.09375 of its intensity at 90 degrees from the light (our calculation from the Eq. 9 values), which matches the paper's 9%.
- Not reproduced: the timing claims (under a second against about two hours), the per-vertex hardware rendering, and the images of Figures 1, 3 and 4.

## Weakness

- The "average under 1%, maximum under 5%" statement rests on 3 probes, with no per-probe numbers and no stated normalizer.
- The paper ties the 9% bound to the shape of the clamped cosine, which one directional light excites fully, but does not measure how close natural lighting comes to that bound. If the mechanism is right, the maximum error of a probe should grow with how much of its energy sits in a few bright pixels. The gallery has 6 more angular-map probes the paper did not use (beach, building, campus, galileo, kitchen, uffizi). Whether any holds a compact bright source is unknown: they have not been downloaded or opened.

## Prior work

- Basri and Jacobs, "Lambertian reflectance and linear subspaces" (ICCV 2001), reference [2] of the paper, reached the 9-dimensional result independently and is the source of the 3% average-error statement.
- No literature search ran at quick depth, so whether later work measured 9-term errors per probe against light concentration is not known.

## Outcomes

- Useful: on the 6 held-out probes, a lighting statistic fixed before the seal (the share of total intensity in the brightest 1% of solid angle) ranks the 9-term maximum error, and removing that brightest 1% lowers the error as predicted; or the paper's 5% statement fails on a named held-out probe by a measured margin.
- Tie or null: the rank correlation stays below the precision floor (inconclusive), or every held-out probe stays under 5% with no relation to concentration, in which case the paper's statement extends to the rest of the gallery.
- Failure: the baseline misses the Figure 2 tolerance (the discrepancy becomes the finding and the extension does not run on an unverified pipeline), or the reference integral cannot resolve 0.25 percentage points of maximum error.
