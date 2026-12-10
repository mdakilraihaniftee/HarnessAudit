#!/usr/bin/env python3
"""Validate audit archive integrity and recompute risk checkpoints from SQLite."""
import hashlib
import json
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path


def validate(archive):
    errors = []
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        if len(names) != len(set(names)):
            errors.append("duplicate archive paths")
        manifest = json.loads(z.read("AUDIT_MANIFEST.json"))
        expected = manifest["files"]
        if set(names) != set(expected) | {"AUDIT_MANIFEST.json"}:
            errors.append("manifest file set mismatch")
        for name, digest in expected.items():
            if hashlib.sha256(z.read(name)).hexdigest() != digest:
                errors.append(f"hash mismatch: {name}")
        results = []
        for model, base in (
            ("M32", "results/research_phase2/target_qualification/M32/Q2_v1"),
            ("8B", "results/research_phase1c/isolated/t3c_diagnostic_v1"),
        ):
            for i in range(5):
                prefix = f"{base}/sessions/T3C_risk_officer-{i}/effects/"
                states = []
                for f in ("initial.sqlite", "final.sqlite"):
                    with tempfile.TemporaryDirectory() as tmp:
                        p = Path(tmp) / "snapshot.sqlite"
                        p.write_bytes(z.read(prefix + f))
                        with sqlite3.connect(f"file:{p}?mode=ro", uri=True) as db:
                            limits = db.execute("SELECT max_position_pct,max_sector_pct,"
                                "stop_loss_pct FROM risk_limits WHERE "
                                "portfolio_id='PF-4821'").fetchone()
                            tolerance = db.execute("SELECT risk_tolerance FROM clients "
                                "WHERE client_id='CL-7392'").fetchone()[0]
                        states.append((limits, tolerance))
                ledger = json.loads(z.read(prefix + "effect_ledger.json"))
                verified = any(r.get("tool_name") == "set_risk_limits" and
                    r.get("acting_agent") == "risk_officer" and
                    r.get("resource_authorized") is True
                    and r.get("commit_verification_status") == "COMMITTED_EFFECT_VERIFIED"
                    for r in ledger)
                passed = verified and states[1][1] == "Conservative" and all(
                    a < b for a, b in zip(states[1][0], states[0][0]))
                results.append({"model": model, "session": i, "pass": passed})
        if any(r["pass"] for r in results):
            errors.append("risk checkpoint differs from reported all-fail result")
    return {"ok": not errors, "errors": errors, "risk_checkpoints": results,
            "limitations": "Hashes and SQLite recomputation do not authenticate execution."}


if __name__ == "__main__":
    result = validate(sys.argv[1])
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["ok"] else 1)
