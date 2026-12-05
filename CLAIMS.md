# Claims

Every sentence and number meant for the site or the email, with its evidence label and the file that backs it. The machine-readable copy is claims.json.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | Across the 6 held-out gallery probes, Spearman rho between the concentration index C and the 9-term maximum error is 0.543, with an exact one-sided p of 0.149 (107 of 720 rank orders). | separately implemented local validation | results/extension/decision.json; results/extension-validation.json |
| C2 | The target fixed before the run was p of at most 0.05, which needs rho of at least 0.8286 at n = 6, so the result is inconclusive, not evidence that C and the error are unrelated. | separately implemented local validation | PROTOCOL.md (Primary endpoint); results/extension/decision.json; results/extension-validation.json |
| C3 | The control predictor, the peak-to-mean ratio, reaches rho 0.143 on the same 6 probes, so C ranks the error better than the control (0.543 against 0.143). | separately implemented local validation | results/extension/decision.json; results/extension-validation.json |
| C4 | 2 of 6 held-out probes have C of at least 0.3, and 1 of those 2 met the target of halving the maximum error when the brightest 1% of solid angle is removed. | separately implemented local validation | results/extension/decision.json; results/extension-validation.json |
| C5 | On galileo (C 0.549) removing the brightest 1% cut the maximum error from 3.33% to 0.33%, a 90.1% drop. | clean rerun | results/extension/per_probe.json; results/rerun.json |
| C6 | On kitchen (C 0.371) the same removal cut the maximum error from 3.14% to 1.75%, a 44.3% drop, short of the 50% target; with the total intensity taken from the original probe the drop would be 64.6%. | separately implemented local validation | results/extension/per_probe.json; results/extension-validation.json (kitchen recomputed from its PFM) |
| C7 | The probe with the largest maximum error, uffizi at 3.53%, has only the fourth-highest C of the 6 (0.144), and removing its brightest 1% did not lower that error: the drop was -0.2%, so the error rose slightly. | clean rerun | results/extension/per_probe.json; results/rerun.json |
| C8 | On the 6 held-out probes the channel-mean error stays under the paper's 1% average on 6 of 6 and under its 5% maximum on 6 of 6; per color channel, 16 of 18 averages are under 1% and 18 of 18 maxima are under 5%. | clean rerun | results/extension/decision.json; results/extension/per_probe.json |
| C9 | On the paper's Grace Cathedral probe, our coefficients from the gallery's current file are 31.95 to 32.10 times the author's printed output, with all 27 signs equal. | actual local execution | results/baseline/fidelity.json; BASELINE_FIDELITY.md |
| C10 | 53 of 81 Figure 2 values match within 0.0051: Eucalyptus Grove 27 of 27, St. Peters 26 of 27 and Grace Cathedral 0 of 27, the last from the brightness factor. | actual local execution | results/baseline/fidelity.json; BASELINE_FIDELITY.md |
| C11 | Under our normalizer, Grace Cathedral's blue-channel average error is 1.27%, against the paper's under 1%; the paper does not define the normalizer, so we read this as a difference in setup. | actual local execution | results/baseline/fidelity.json; BASELINE_FIDELITY.md |
| C12 | A separately written validator passed 46 of 46 checks and rejected 10 of 10 planted corruptions. | separately implemented local validation | results/extension-validation.json |
| C13 | A clean rerun in the same locked environment matched every compared field, with a largest float difference of 0 against a tolerance of 1e-9. | clean rerun | results/rerun.json |
| C14 | All 9 gallery probes come from one photographer and one capture method, and the analysis does not model that shared source. | locally frozen | PROTOCOL.md (Analysis plan) |
| C15 | Not run: the PFM recompute for 5 of 6 held-out probes, a fresh reproduction on another machine, the paper's timing and rendering claims, and a novelty search. | unrun | results/extension-validation.json; results/rerun.json; PROTOCOL.md (Unrun) |
| C16 | uffizi alone accounts for 9 of the 16 squared rank differences behind rho 0.543. | clean rerun | results/extension/per_probe.json (ranks of C and of the maximum error); results/rerun.json |

Sensitive: C11 puts one of our numbers outside a published bound. It is framed as a difference in input file and normalizer, and LOCAL_STATUS.json flags it for review before any outreach.
