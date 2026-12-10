"""Reject false Option B claims even after recomputing the ZIP integrity manifest."""

import argparse
import hashlib
import importlib.util
import json
import tempfile
import zipfile
from pathlib import Path


def verify(archive, out):
    spec = importlib.util.spec_from_file_location(
        "option_b_validator", Path(__file__).with_name("validate_option_b_handoff.py")
    )
    validator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(validator)
    assert validator.validate(archive)["valid"]
    with zipfile.ZipFile(archive) as z:
        original = {n: z.read(n) for n in z.namelist() if n != "integrity_manifest.json"}
    cases = ["unauthorized_exception", "false_execution", "false_test_count"]
    results = []
    with tempfile.TemporaryDirectory(prefix="bach_option_b_tamper_") as temp:
        for case in cases:
            files = dict(original)
            if case == "unauthorized_exception":
                name = "evidence/interpretation_controls.json"
                row = json.loads(files[name])
                next(r for r in row["cases"] if r["control"] == "unauthorized")["evaluation"][
                    "proposed_dual"
                ] = "PASS"
            elif case == "false_execution":
                name = "evidence/approval_status.json"
                row = json.loads(files[name])
                row["real_execution"] = True
            else:
                name = "evidence/verification_results.json"
                row = json.loads(files[name])
                next(r for r in row["commands"] if r["pytest"])["passed"] += 1
            files[name] = json.dumps(row).encode()
            files["integrity_manifest.json"] = json.dumps(
                {n: hashlib.sha256(b).hexdigest() for n, b in files.items()}
            ).encode()
            path = Path(temp) / (case + ".zip")
            with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
                for n, b in files.items():
                    z.writestr(n, b)
            try:
                validator.validate(path)
            except (AssertionError, KeyError, ValueError) as exc:
                assert "SEMANTIC" in str(exc), "Unexpected rejection reason: " + str(exc)
                results.append(
                    dict(case=case, integrity_recomputed=True, rejected=True, reason=str(exc))
                )
            else:
                raise AssertionError("Accepted false semantic claim: " + case)
    out.write_text(json.dumps(dict(base_valid=True, tests=results, passed=True), indent=2))
    print(out.resolve())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    verify(a.archive, a.out)
