"""Run one command and keep a gzip receipt: python scripts/with_receipt.py <receipt.json.gz> -- <command ...>"""
import sys

import common
from prt import integrity

if __name__ == "__main__":
    receipt, cmd = sys.argv[1], sys.argv[sys.argv.index("--") + 1:]
    rec = integrity.run_with_receipt(cmd, receipt, cwd=common.PKG, timeout=1800)
    sys.stdout.write(rec["stdout"])
    sys.stderr.write(rec["stderr"])
    sys.exit(1 if rec["returncode"] != 0 else 0)
