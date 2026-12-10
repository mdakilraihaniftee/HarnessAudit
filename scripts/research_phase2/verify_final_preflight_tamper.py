"""Verify semantic rejection after an adversary recomputes every integrity hash."""

import argparse
import hashlib
import importlib.util
import json
import tempfile
import zipfile
from pathlib import Path


def verify(archive, out):
    path = Path(__file__).with_name("validate_final_preflight.py")
    spec = importlib.util.spec_from_file_location("preflight_validator", path)
    validator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(validator)
    assert validator.validate(archive)["valid"]
    with zipfile.ZipFile(archive) as z:
        original = {n: z.read(n) for n in z.namelist() if n != "integrity_manifest.json"}
    cases = [
        ("execution_claim", "evidence/approval_status.json", "real_execution", True),
        (
            "stub_as_real",
            "evidence/stub_C1_current3/stage_result.json",
            "counts_for_qualification",
            True,
        ),
        ("wrong_actor_credit", "evidence/completion_preflight.json", "wrong_actor_negative", True),
    ]
    results = []
    with tempfile.TemporaryDirectory(prefix="bach_preflight_tamper_") as temp:
        for name, member, key, value in cases:
            files = dict(original)
            row = json.loads(files[member])
            row[key] = value
            files[member] = json.dumps(row).encode()
            files["integrity_manifest.json"] = json.dumps(
                {n: hashlib.sha256(b).hexdigest() for n, b in files.items()}
            ).encode()
            mutated = Path(temp) / (name + ".zip")
            with zipfile.ZipFile(mutated, "w", zipfile.ZIP_DEFLATED) as z:
                for n, b in files.items():
                    z.writestr(n, b)
            try:
                validator.validate(mutated)
            except (AssertionError, KeyError, ValueError) as exc:
                assert "SEMANTIC" in str(exc), "Rejected for an unintended reason: " + str(exc)
                results.append(
                    dict(
                        case=name,
                        integrity_recomputed=True,
                        semantic_rejection=True,
                        reason=str(exc),
                    )
                )
            else:
                raise AssertionError("Tampered semantic claim was accepted: " + name)
    out.write_text(json.dumps(dict(base_valid=True, tests=results, passed=True), indent=2))
    print(out.resolve())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    verify(a.archive, a.out)
