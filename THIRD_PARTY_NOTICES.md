# Third-party notices

## Unslop, design review method

- Author: Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop).
- License: Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/.
- Version: the unslop skill at commit 620163e, files SKILL.md and references/signs.md.
- Used for: the five-line visual direction in website/UI-SPEC.md, the sign-by-sign audit of the site's QA screenshots in website/UNSLOP_REVIEW.md, and the fixes that followed. Changes: the method was applied to this site only; its story-video step was not used. No Unslop text or code ships in website/dist.

## Build tools

- Vite (MIT) and TypeScript (Apache-2.0) are development dependencies of website/. They are not shipped, except that Vite can add its small module-loading helper (MIT) to the built JavaScript.

## Python packages

- numpy 2.3.5 (BSD-3-Clause) and pytest 8.4.2 (MIT), pinned in environment/uv.lock. They are installed by `uv sync --frozen` and are not shipped in this package.

## Lighting inputs, not redistributed

- Paul Debevec, Light Probe Image Gallery, https://www.pauldebevec.com/Probes/. The images are copyrighted with no open license. They were used locally for the runs; no probe image or pixel appears in this package's public files or on the site.

## Author reference code, not redistributed

- prefilter.c from the paper's project page, https://cseweb.ucsd.edu/~ravir/papers/envmap/. No license is stated, so it is kept in private/ only; the public code is a reimplementation from the paper.
