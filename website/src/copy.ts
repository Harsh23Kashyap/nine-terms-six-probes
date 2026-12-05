// Every visible string the page adds around the claims. build/check_projection.py scans this file:
// any number written here must also be a claims.json display value or sit in claims-allow.txt.
export const copy = {
  question: "On light probes the paper did not use, does the brightest 1% of the light predict which probes 9 terms fit worst?",
  paperHeading: "What the paper reports",
  paperText:
    "Ramamoorthi and Hanrahan showed that 9 spherical-harmonic coefficients per color channel hold the light a diffuse surface receives from a distant environment, with an average error under 1% and a maximum pixel error under 5% of the total intensity.",
  oursHeading: "Our test on six held-out gallery probes",
  verdictLabel: "Result",
  action: "Open the probe bench",
  exampleHeading: "One saved probe: galileo, held out",
  exampleSetting: "Brightest 1% of solid angle removed",
  exampleC: "C, brightest 1% share",
  exampleBefore: "Maximum error",
  exampleAfter: "After removal",
  exampleDrop: "Drop",

  paperHalf: "The paper: irradiance from 9 numbers",
  aimHeading: "What it set out to do",
  aimText:
    "Shading a diffuse object under a measured environment, such as a light probe photographed in a real room, normally means integrating the incoming light over the whole sphere for every surface direction. The paper shows that the result is smooth enough to be held in 9 coefficients, and turns shading into a short formula.",
  methodHeading: "Its method in plain terms",
  methodText:
    "Weight each probe pixel by the solid angle it covers and sum it against the spherical harmonics of bands 0, 1 and 2. That gives 9 numbers per color channel. Shading a surface with a given normal is then a quadratic polynomial in the normal, cheap enough to evaluate for every pixel.",
  triangleCaption: "The 9 coefficients of one color channel, by band",
  reproHeading: "Our rebuild of the method on the paper's three probes",
  reproNote: "We read these gaps as differences in the input file, not as errors in the paper.",

  oursHalf: "Our study: the added test and our setup",
  readPaper: "Read the paper half",
  readOurs: "Read our half",
  testHeading: "The test on six held-out gallery probes, fixed before the run",
  testText:
    "C is the share of a probe's total intensity that falls in its brightest 1% of solid angle. Before any held-out probe was decoded, the test was written down and hashed: across the 6 gallery probes the paper did not use, C should rank the 9-term maximum error with an exact one-sided p of at most 0.05, do at least as well as the peak-to-mean ratio, and removing the brightest 1% should halve the maximum error on every probe with C of at least 0.3.",
  removalHeading: "Removal check on the held-out probes with C of at least 0.3",
  uffiziHeading: "The held-out probe that breaks the ranking: uffizi",
  boundsHeading: "The paper's error bounds on the six held-out probes",
  setupHeading: "Where our setup differs: Grace Cathedral under our normalizer",

  benchHeading: "Probe bench: the six held-out probes",
  benchIntro:
    "Pick a held-out probe to read its saved evidence, then a second one to compare. Every value comes from the claims file; the two orders come from the validated per-probe results.",
  probeLegend: "Held-out probe",
  aboveFloor: "C at or above 0.3",
  belowFloor: "C under 0.3",
  sheetSetting: "Held-out probe, extension run",
  orderC: "Order by C",
  orderError: "Order by maximum error",
  removal: "Removal check",
  inCheck: "in the check, C at or above 0.3",
  notInCheck: "not in the check, C under 0.3",
  bounds: "Paper's bounds, channel mean",
  boundsBoth: "under 1% average and under 5% maximum",
  boundsAvgOnly: "under 1% average, not under 5% maximum",
  boundsMaxOnly: "under 5% maximum, not under 1% average",
  boundsNone: "under neither bound",
  ownClaims: "Claims about this probe",
  noOwnClaims:
    "No claim states this probe's own values, so the bench shows only its place in the two orders and the claims that cover all six.",
  cohortClaims: "Claims that cover all six",
  compareLabel: "Compare with",
  agree: "the two orders agree for this pair",
  disagree: "the two orders disagree for this pair",
  chartHeading: "Rank crossing: C against the 9-term maximum error",
  chartLeft: "By C, highest at top",
  chartRight: "By maximum error, highest at top",
  legendSelected: "Selected",
  legendCompared: "Compared",
  legendOther: "Other probes",
  orderCText: "By C, highest first",
  orderErrorText: "By maximum error, highest first",
  play: "Step through the six probes",
  pause: "Pause",
  reset: "Reset",
  stateReady: "ready",
  statePlaying: "playing",
  statePaused: "paused",
  stateDone: "done",
  reducedNote: "Motion is reduced on this device, so the step-through is off. Pick probes from the list instead.",
  exportButton: "Export this comparison",
  exportDone: "Saved",
  labelPrefix: "Label",
  evidencePrefix: "Evidence",

  benchHow: "How the probe bench works",
  benchHowText: [
    "The page loads data.json, which a build script writes only from results that passed the separate validation and whose input hashes still match.",
    "The order of the six probes by C and by maximum error is computed at build time from the per-probe results file. The page prints no value that is not in the claims file.",
    "The export holds the two probes, their orders, whether the orders agree, the claim ids and texts used, the package version and the data hash. The bundled checker, tools/check_export.py, recomputes the orders from the results file and checks every field.",
  ],
  protocolHeading: "The extension protocol",
  protocolText: [
    "The protocol, the runner, the tests and the lockfiles were hashed on this laptop before the run, so the label is locally frozen, not publicly registered.",
    "The sealed runner ran once on the six held-out probes, and its first outputs were kept as written.",
    "The verdict rule: supported needs every part of the test to pass. Not supported needs p above 0.05 and, on every probe with C of at least 0.3, a change in the maximum error no larger than a small margin fixed in the protocol. Anything else is inconclusive.",
  ],
  reproDetailsHeading: "Reproduction details",
  reproDetailsText: [
    "Our code reimplements the paper's equations in numpy, using the probe coordinate mapping that the author's reference program documents. That program has no license, so it was read for reference, kept private and not copied here.",
    "The paper's Figure 2 equals the program output only after a fixed scaling that a comment in the author's code states and the paper does not.",
    "The inputs are the gallery's current files. For Grace Cathedral these differ from the file the author ran.",
  ],
  limitsHeading: "Methods and limits",
  limitsText: [
    "The error normalizer, the grid of surface normals and the reference integral are our choices, fixed before the runs. The paper states none of them.",
  ],
  evidenceHeading: "Evidence and checks",
  evidenceText: [
    "Nothing on this page is labelled fresh reproduced: the clean rerun used the same locked environment on the same laptop.",
    "This page was checked locally with axe and Lighthouse. No spoken screen-reader session was run.",
  ],
  sourcesHeading: "Sources and licenses",
} as const;

export const ordinals = ["highest", "second-highest", "third-highest", "fourth-highest", "fifth-highest", "lowest"];

export const sources: { text: string; href: string; note: string }[] = [
  {
    text: "Ravi Ramamoorthi and Pat Hanrahan, An Efficient Representation for Irradiance Environment Maps, SIGGRAPH 2001",
    href: "https://doi.org/10.1145/383259.383317",
    note: "The paper. Publisher copyright; read from the author-hosted copy.",
  },
  {
    text: "Paper project page",
    href: "https://cseweb.ucsd.edu/~ravir/papers/envmap/index.html",
    note: "Links to the author's reference program, which has no license and is not copied here.",
  },
  {
    text: "Paul Debevec, Light Probe Image Gallery",
    href: "https://www.pauldebevec.com/Probes/",
    note: "The lighting inputs. The images are copyrighted, were used locally only and are not shown or redistributed here.",
  },
  {
    text: "Unslop by Damir Sokolovsky",
    href: "https://heydamir.design/unslop",
    note: "Design review method used for this page, CC BY 4.0.",
  },
];
