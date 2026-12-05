# src

`shirr.py`: the 9-term spherical-harmonic irradiance method of Ramamoorthi and Hanrahan (SIGGRAPH 2001, Eq. 3, 10 and 13), reimplemented in numpy from the paper's equations, plus the brute-force reference irradiance, the error statistics, the concentration index C, the peak-to-mean ratio, the brightest-1% removal and the exact Spearman test. No code is copied from the author's unlicensed prefilter.c.

This file is sealed by results/freeze.json; any change breaks the seal and the runners refuse to start. It has no command of its own: the scripts in scripts/ import it, and tests/ tests it.
