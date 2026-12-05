# Paper selection: Ravi Ramamoorthi (UC San Diego)

Checked 2026-12-01. Quick depth: two candidates, take the first that passes the feasibility gate (CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment plus its clean rerun under 30 minutes of CPU).

## Candidate 1: An Efficient Representation for Irradiance Environment Maps

- Venue and year: SIGGRAPH 2001, proceedings pages 497 to 500, DOI 10.1145/383259.383317.
- Authors: Ravi Ramamoorthi (first of 2) and Pat Hanrahan, both Stanford University (paper header and the OpenAlex record for the DOI).
- Open-access PDF: https://cseweb.ucsd.edu/~ravir/papers/envmap/envmap.pdf (author's official page, 4 pages, sha256 0ea018d0592d3b794d1af6d1053d8ecc92d7a330c1acb4dba00991f43858d1fb).
- Code: the project page links the author's prefilter.c (355 lines of C, last modified April 13, 2001). Neither the file nor the project page states a license, so it stays in private/ as a reference and the reproduction reimplements equations 3, 10, 12 and 13 of the paper in numpy (pip).
- Data: Paul Debevec's Light Probe Image Gallery, https://www.pauldebevec.com/Probes/ (grace_probe, rnl_probe for Eucalyptus Grove, stpeters_probe; 12.0 MB, 9.7 MB and 27.0 MB as PFM). The page says "Images Copyright © 1998, 1999 Paul Debevec. If you'd like to use them, let us know !." That is a public download with no open license, so the files stay in the shared cache, are used locally only, and public files carry derived numbers, never the images.

Feasibility gate:

| Check | Result |
|---|---|
| Authorship | pass: first author |
| Access | pass: official PDF |
| Artifact | pass with caveat: author's C reference has no license (private only); the method is closed-form, so a numpy reimplementation is short |
| Data | pass with caveat: public download under copyright, local use only, not redistributed |
| Compute fit | pass: prefiltering is 9 weighted sums over at most 1500 x 1500 = 2.25 million pixels; a brute-force reference irradiance map is a chunked matrix product over a downsampled probe. Estimated at under 5 minutes of CPU per run, clean rerun included (an estimate, not a timing) |
| Scale | pass: the paper's own scale (full probes, 256 x 256 irradiance maps) fits with no reduction |

What can be checked: the Figure 2 table (9 coefficients x 3 colors x 3 probes = 81 values, which the caption offers "for checking the correctness of implementations"), and the stated errors of the 9-term approximation on these probes (average under 1%, maximum pixel error under 5%) against the worst-case bound of 9%. The prefiltering speed claim (under a second against about two hours) is a wall-clock timing and is out of scope.

Substance scores:

| Criterion | Score | Reason |
|---|---|---|
| Scientific value (30) | 25 | quantitative, checkable claims behind the 9-coefficient irradiance approximation |
| Centrality (25) | 24 | first-author paper on spherical-harmonic lighting, the core of his signal-processing line of work |
| Headroom (20) | 13 | error normalization is stated in words only; only 3 probes are reported; worst-case lighting is bounded, not measured |
| Scale invariance (15) | 15 | runs at the paper's full scale |
| Application and fit (10) | 9 | analytic CPU experiment on public HDR light probes |
| Total (100) | 86 | |

## Candidate 2: Volumetrically Consistent 3D Gaussian Rasterization

- Venue and year: arXiv 2412.03378, v1 2024-12-04, latest version 2025-05-21 (arXiv API). Venue not checked in this stage.
- Authors: Chinmay Talegaonkar, Yash Belhe, Ravi Ramamoorthi (third of 4), Nicholas Antipa (arXiv API). The API gives no affiliations and the PDF was not opened, because the paper failed the compute check first.
- Open access: https://arxiv.org/abs/2412.03378
- Code: https://github.com/chinmay0301ucsd/Vol3DGS, MIT License (LICENSE file read: "Copyright (c) 2025 Chinmay Talegaonkar"). The README says the slangtorch rasterizer "requires a system-wide nvcc/cuda-toolkit installation" and was tested "on a 3090 Ti".
- Data: NeRF synthetic, Mip-NeRF 360, Tanks and Temples, Deep Blending (README). Licenses not checked after the compute failure.

Feasibility gate:

| Check | Result |
|---|---|
| Authorship | pass: third of 4 authors |
| Access | pass: arXiv |
| Artifact | pass: MIT-licensed code |
| Data | not checked |
| Compute fit | fail: CUDA toolkit and NVIDIA GPU required, no CPU path documented |
| Scale | fail: no CPU scale at which the rasterizer runs |

Substance scores (given for completeness; the gate already failed):

| Criterion | Score |
|---|---|
| Scientific value (30) | 22 |
| Centrality (25) | 16 |
| Headroom (20) | 12 |
| Scale invariance (15) | 2 |
| Application and fit (10) | 2 |
| Total (100) | 54 |

## Chosen paper

Chosen paper: An Efficient Representation for Irradiance Environment Maps (Ramamoorthi and Hanrahan, SIGGRAPH 2001).

Why it won: it is the first candidate to pass all six gate checks (two with stated caveats), it runs at the paper's full scale on a CPU in minutes, and it publishes 81 coefficient values and explicit error figures to check. Candidate 2 fails the compute check. No candidate was named or offered by the professor.
