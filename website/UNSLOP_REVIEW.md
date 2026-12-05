# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md. Credit and license are in THIRD_PARTY_NOTICES.md.

## Screens looked at

From the first QA run, opened as images (3 of the 3 allowed), each tiled into one sheet in qa/review/ so the full page could be read:

- desktop-home.png, 1440 by 3785, as qa/review/desktop-home-2col.png
- tablet-text-200.png, 768 by 13307, as qa/review/tablet-text-200-4col.png
- phone-text-250.png, 390 by 29572, as qa/review/phone-text-250-8col.png

The screenshots from the rerun were not opened as images. They were checked by the QA runner (42 of 42 checks passed), by image height and by a search for repeated bands, as recorded under "After the fixes".

## Direction

- Product: a study page that checks a lighting approximation against saved results, for graphics researchers.
- Character: exact, calm, a little photographic.
- World: light probes, photographic paper and darkroom grey; diffuse skylight blue as the one accent.
- Moments: the rank-crossing chart in the bench and the saved galileo reading on the first screen.
- Signature: the nine-term band triangle, as the site mark and the method figure.

## Audit of the first run

Signs found, with where they were and the fix:

1. Layout, an empty corner beside the headline (desktop first screen). The question sat in the text column and the saved reading was centered against the whole column, leaving an empty corner beside the question. Fix: the question spans the split; the text blocks and the reading start on one line below it.
2. Spacing, figures off their line (saved reading card, desktop and tablet). One label wrapped to two lines, so 0.549 sat lower than 3.33% in the same row. Fix: a shorter label and figures aligned to the bottom of each row.
3. Spacing, uneven control rows (bench, desktop). The three step-through buttons wrapped with Reset alone on a second row. Fix: Play on its own row, Pause and Reset sharing the next one.
4. Repetition, the same sentence twice in view. C16 sat both in our half and under the chart, and C5 both in the saved reading and in our half. Fix: the chart keeps only the two order sentences; the saved reading keeps its figures and claim id.
5. Enlarged text, a page too long to capture (phone at 250%). The page was 29,572 px tall; beyond Chromium's 16,384 px full-page capture limit the screenshot repeated the top of the page, so the bench and footer never showed. Fix: below 40em each half shows its heading and a "Read the paper half" or "Read our half" control instead of its full text, the hero paragraph is shorter, and the two paper-bound facts in the evidence sheet are one fact.
6. QA, a one-pixel status box. The loading line was kept as screen-reader-only text after load, and the runner read it as text squeezed into a narrow column at 200% and 250%. Fix: the line is announced, then hidden.

Signs looked for and not found: hue gradients, gradient text, glows and colored shadows, blobs, neon borders, emoji, sparkle or "New" badges, uppercase tracked labels, weights above 500, italic emphasis, negative tracking, exclamation marks, trailing periods on labels and buttons, pills, rainbow or glowing chart marks, sparkline stat cards, looping or bouncy motion, `transition-all`. The chart uses one accent for the selected probe, primary text for the compared one and neutral grey for the rest.

Template check: the band triangle, the rank-crossing chart and copy built from light probes and the 9 coefficients would not fit another product with the name swapped.

## After the fixes

- QA rerun: 42 of 42 checks passed (qa/qa-report.json); the first report is in qa/history/.
- phone-text-250.png is 15,619 px tall and tablet-text-200.png is 12,835 px, both under the 16,384 px capture limit. A search for the top 400 px band repeated further down, in 50 px steps, found none in either.
- Lighthouse on localhost: performance 100 and accessibility 100 on mobile and desktop; layout shift 0 on mobile and 0.003 on desktop.
- Not checked: a spoken screen-reader session and a usability session with people.
