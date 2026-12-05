# Data and licenses

| Item | Source | License or terms | In this package |
|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/ source, build and tools) | written for this study | MIT (LICENSE) | yes |
| Our text and derived numbers (README.md, FINDINGS.md, CLAIMS.md, claims.json, results/) | written for this study | MIT (LICENSE) | yes |
| Paper: "An Efficient Representation for Irradiance Environment Maps", Ramamoorthi and Hanrahan, SIGGRAPH 2001 | https://doi.org/10.1145/383259.383317; author copy https://cseweb.ucsd.edu/~ravir/papers/envmap/envmap.pdf | publisher copyright | no; cited, and its printed Figure 2 values are quoted in tests/fixtures/figure2.json for checking |
| Author reference code prefilter.c | https://cseweb.ucsd.edu/~ravir/papers/envmap/prefilter.c | no license stated | no; read only, kept out of every public file |
| Light probes: grace, rnl, stpeters (development) and beach, building, campus, galileo, kitchen, uffizi (held out) | Paul Debevec, Light Probe Image Gallery, https://www.pauldebevec.com/Probes/ | "Images Copyright © 1998, 1999 Paul Debevec"; no open license | no; downloaded for local use, pinned by sha256 in environment/inputs.lock.json, and only derived numbers appear here |
| Python packages numpy 2.3.5 and pytest 8.4.2 | PyPI, pinned in environment/uv.lock | numpy BSD-3-Clause; pytest MIT | no; installed by `uv sync --frozen` |
| Vite and TypeScript | npm, pinned in website/package-lock.json | Vite MIT; TypeScript Apache-2.0 | no; development dependencies of the site (Vite may add its small MIT module-loading helper to the built JavaScript) |

The probe images may not be redistributed. Anyone rerunning the study downloads them from the gallery and checks the hashes in environment/inputs.lock.json.
