# Website: nine terms, six probes

Static site for the study of Ramamoorthi and Hanrahan's irradiance environment maps. Vite and TypeScript, no framework, no fonts or images downloaded.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `build/project_data.py` writes `public/data.json` only from validated results and stops if a validation failed or an input hash changed.
- `npm run check` compares every field of `dist/data.json` back to claims.json and results/, and every number in the page's own copy back to the claims (structural numbers are listed in `claims-allow.txt`).
- `python3 tools/check_export.py <file>` checks a comparison exported from the probe bench.
- `SITE_BASE` sets the base path at build time; the default is relative.
- Design decisions are in `UI-SPEC.md`; the screenshot review is in `UNSLOP_REVIEW.md`.
