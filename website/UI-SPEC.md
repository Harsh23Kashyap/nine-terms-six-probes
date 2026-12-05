# UI spec: nine terms, six probes

## Audience and job

Readers who know rendering, starting with the paper's author, and Harsh when he explains the study. The page has one job: show what the paper reports about lighting a diffuse object with 9 numbers per color channel, how close our reimplementation came on the paper's own probes, and what our added test found on the gallery probes the paper did not use. The probe bench lets a reader pick a held-out probe, read the saved evidence for it, set it against a second probe and export that comparison with provenance.

## Direction

- Product: a study page that checks a lighting approximation against saved results, for graphics researchers.
- Character: exact, calm, a little photographic.
- World: light probes are photographs of a chrome ball in a real room or sky, printed and measured. The neutrals sit near photographic paper and darkroom grey; the accent is diffuse skylight blue, the low-frequency light that the 9 terms keep. The brightest 1% (sun, lamps, windows) is what the terms smooth away, so it is drawn in ink, never in a bright color.
- Moments: the rank-crossing chart in the bench, where one probe's line crosses the others, and the saved galileo reading on the first screen, set as large figures.
- Signature: the nine-term band triangle (rows of 1, 3 and 5 cells for bands 0, 1 and 2). It is the site mark and the method figure, and appears nowhere else.

## Type pairing

System stacks only, so nothing is downloaded and no font license is needed.

- Headings and text: Palatino ("Palatino", "Palatino Linotype", "Book Antiqua", serif). A book face from the period of the paper; reads well at 250%.
- Labels and controls: Avenir Next ("Avenir Next", "Avenir", "Segoe UI", sans-serif).
- Coefficient names, probe names and figures: Menlo ("Menlo", "SF Mono", Consolas, monospace), with tabular figures.
- Scale (rem, 1.25 ratio from 1rem = 16px): 0.8125, 0.875, 1, 1.25, 1.5625, 1.9531, 2.4414. Weights 400 and 500 only. Sentence case everywhere, no tracked capitals, no italic for emphasis.

## Palette with contrast

Values come from `palette.json`; ratios are computed by `python3 -m prt contrast website/palette.json` and recorded in qa/contrast.txt.

| Role | Light | Dark |
|---|---|---|
| Page | #f3f3f0 | #16181b |
| Raised surface | #fbfbf9 | #1e2125 |
| Primary text | #1e2124 (14.55 on page) | #ebebe7 (14.88) |
| Secondary text | #464b52 (7.91) | #babdc3 (9.45) |
| Muted text | #5a6068 (5.71) | #a0a5ac (7.18) |
| Accent, marks only | #4774c2 (4.16 on page, ui) | #4774c2 (3.85, ui) |
| Accent as text | #30589f (6.25) | #9db8ee (8.91) |
| Control border | #7b818a (3.53, ui) | #80868f (4.85, ui) |
| Other probe lines in the chart | #787e86 (3.68, ui) | #6f757d (3.83, ui) |
| Selected row | #e6ecf6 with primary text (13.63) | #26303f with primary text (11.14) |
| Primary button | #1e2124 with #fbfbf9 text (15.61) | #ebebe7 with #16181b text (14.88) |

Hairline borders are primary text at 10% opacity and carry no meaning. No gradients, glows or colored shadows.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Card padding 24, page edge 24 (phone 16), 48 between sections, 8 under a heading. Radius 8 for controls, 12 for panels; an inner element inside a 12 radius panel with 4 padding uses 8.

## Layout archetype

Light-meter reading split. First screen: the question and the two short result blocks (what the paper reports; our test on six held-out probes, with its denominator and the control) on the left, one saved probe reading (galileo) on the right, one action under the text. Then the paper half beside our half, each under headings that name their own setting. Then one probe bench: probe list, evidence sheet, compare picker, step-through and export around one six-probe rank-crossing chart. Then closed disclosures for the bench, the extension protocol, the reproduction, methods and limits, evidence and checks, and sources and licenses. Text stacks in reading order on phones and at 200% and 250% text.

## Signature visualisation

The rank-crossing chart: two columns of six marks, the held-out probes ordered by C (share of total intensity in the brightest 1% of solid angle) and by the 9-term maximum error, highest at the top, with a line for each probe. The selected probe is drawn in the accent, the compared probe in primary text, the other four in the chart grey. uffizi's line crosses the rest, which is the visible form of claim C16. Ranks are computed from the validated per-probe file at build time; no axis numbers are printed, so every figure on the page stays a claims.json value. An ordered-list text version sits under the chart.

The band triangle (signature detail) is drawn in the header mark and once in the method section, with coefficient names in Menlo.

## Control states

- Probe rows (native radio inputs): default surface; hover one surface step; focus-visible 3px outline in primary text with 2px offset; checked = selected-row fill, a 4px accent-as-text bar at the inline start and a filled radio dot, so the state does not rest on color alone.
- Compare picker (native select): border in control border color, same focus ring.
- Buttons: primary is filled with primary text color; secondary is outlined. Hover darkens or lightens one step; pressed scales to 0.98; disabled at 50% opacity with `aria-disabled`.
- Loading: `aria-busy="true"` status line. Error: plain sentence plus a Retry button.
- All controls at least 44px tall.

## Motion

No entrance animation and no looping motion. Color and background transitions at 120ms ease-out on controls. The step-through is user-started, moves through the six probes once at 1.6 s a step, can be paused or reset, pauses when the tab is hidden, and is not offered under reduced motion (the Play control is hidden and a sentence says why).

## Copy tone

Plain and specific. Headings name the setting they cover. Claim sentences are shown exactly as written in claims.json; connective text adds no number of its own. No exclamation marks, no trailing periods on labels and buttons, no hype words.

## References used and the decision each informed

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e, SKILL.md and references/signs.md): the five-line direction, quiet chrome with one accent used only for selection and the chart, weights 400 and 500, no tracked capitals, and the screenshot audit recorded in UNSLOP_REVIEW.md.
2. The /ui skill's design-thinking and color rules: the earthy neutral ramp instead of a default grey, the 4px spacing steps and the type scale, and the decision against an electric blue accent in favor of a muted skylight blue.
3. The paper's own presentation of the 9 coefficients by band (L00 to L22 in Figure 2): the band triangle as the signature and the Menlo coefficient names.
4. Paul Debevec's Light Probe Image Gallery page: the photographic world for the palette. The probe images are copyrighted and are not shown or redistributed; the page draws no probe pixels.
