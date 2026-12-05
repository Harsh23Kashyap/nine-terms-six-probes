# Environment

Setup on a fresh machine (macOS or Linux, CPU only, about 110 MB of downloads).

1. Install uv (https://docs.astral.sh/uv/), then from this folder:

   ```
   uv sync --frozen
   ```

   This creates `.venv` with Python 3.12, numpy 2.3.5 and pytest 8.4.2 exactly as pinned in `uv.lock`.

2. Download the 9 probe files listed in `inputs.lock.json` into one folder and check them:

   ```
   mkdir -p probes && cd probes
   for f in grace rnl stpeters beach building campus galileo kitchen uffizi; do
     curl -L -O "https://www.pauldebevec.com/Probes/${f}_probe.pfm"
   done
   shasum -a 256 *.pfm
   ```

   Every hash must equal the `sha256` in `inputs.lock.json`. The images are copyrighted by Paul Debevec, free to download, and not to be redistributed.

3. Point the scripts at the probes and at the toolkit that provides `prt.integrity`:

   ```
   export PROBE_CACHE=/path/to/probes
   export PRT_TOOLKIT=/path/to/toolkit
   ```

   Without these, the scripts look for `../../cache/datasets/debevec-light-probes` and `../../toolkit` relative to the package.

4. From the package root: `environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests`, then the commands in PROTOCOL.md.
