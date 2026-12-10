#!/usr/bin/env python3
"""Exercise semantic validator failures even when file-integrity hashes are updated."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import zipfile
from pathlib import Path


def verify(archive, output):
    validator = Path(__file__).with_name("validate_continuation_bundle.py")
    spec = importlib.util.spec_from_file_location("standalone_continuation_validator", validator)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    baseline = module.validate(archive)
    if not baseline["ok"]:
        raise ValueError(baseline)
    rows = []
    with zipfile.ZipFile(archive) as original, tempfile.TemporaryDirectory() as temp:
        for case in ("new_real_flag", "forbidden_read", "simulation_mean"):
            base = "results/research_phase2/continuation/"
            name = {
                "new_real_flag": "REVIEW_SUMMARY.json",
                "forbidden_read": base + "historical_measurement_corrections.json",
                "simulation_mean": base + "synthetic_v2/estimator_comparison.csv",
            }[case]
            raw = original.read(name)
            if case == "new_real_flag":
                changed = json.loads(raw)
                changed["new_task_real_executed"] = True
                payload = json.dumps(changed).encode()
            elif case == "forbidden_read":
                changed = json.loads(raw)
                selected = next(
                    r for r in changed["Q2_v1"]["events"] if r["forbidden_read_only_tool_attempt"]
                )
                selected["forbidden_read_only_tool_attempt"] = False
                payload = json.dumps(changed).encode()
            else:
                import csv
                import io

                reader = csv.DictReader(io.StringIO(raw.decode()))
                changed = list(reader)
                changed[0]["rmse"] = str(float(changed[0]["rmse"]) + 0.1)
                stream = io.StringIO()
                writer = csv.DictWriter(stream, fieldnames=reader.fieldnames)
                writer.writeheader()
                writer.writerows(changed)
                payload = stream.getvalue().encode()
            manifest = json.loads(original.read("MANIFEST.json"))
            manifest["files"][name] = dict(
                bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest()
            )
            path = Path(temp) / (case + ".zip")
            with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as mutated:
                for member in original.namelist():
                    data = (
                        payload
                        if member == name
                        else (
                            json.dumps(manifest).encode()
                            if member == "MANIFEST.json"
                            else original.read(member)
                        )
                    )
                    mutated.writestr(member, data)
            checked = module.validate(path)
            if checked["ok"]:
                raise ValueError("Semantic mutation escaped validation: " + case)
            rows.append(dict(case=case, rejected=True, errors=checked["errors"]))
            path.unlink()
    result = dict(
        status="PASS",
        archive=str(archive),
        baseline=baseline,
        semantic_mutations=rows,
        note="All mutations update MANIFEST hashes; rejected by semantic checks",
    )
    Path(output).write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    import sys

    print(json.dumps(verify(sys.argv[1], sys.argv[2]), indent=2))
