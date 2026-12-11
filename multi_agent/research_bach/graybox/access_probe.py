"""Sandboxed access probe: proves what a forecaster process can and cannot read.

Run only through sandbox.launch(). Writes a receipt to <out>/access_probe.json.
"""

from __future__ import annotations

import json
import os
import socket
import sys
from pathlib import Path


def main():
    sys.path.insert(0, os.environ["BACH_BUNDLE"])
    import sandbox  # bundle copy

    receipt = sandbox.bootstrap()
    probes = json.loads(os.environ["BACH_PROBES"])
    out = Path(os.environ["BACH_OUT"])
    results = []
    for p in probes:
        try:
            if p["kind"] == "read":
                with open(p["path"], "rb") as f:
                    f.read(16)
            elif p["kind"] == "list":
                os.listdir(p["path"])
            elif p["kind"] == "write":
                with open(p["path"], "w") as f:
                    f.write("probe")
            elif p["kind"] == "net":
                s = socket.create_connection((p["host"], p["port"]), timeout=3)
                s.close()
            ok = True
            err = None
        except Exception as e:  # noqa: BLE001
            ok, err = False, f"{type(e).__name__}: {e}"
        results.append(dict(**p, allowed=ok, error=err, passed=ok == p["expect_allowed"]))
    (out / "access_probe.json").write_text(
        json.dumps(dict(sandbox=receipt, probes=results), indent=2, sort_keys=True)
    )


if __name__ == "__main__":
    main()
