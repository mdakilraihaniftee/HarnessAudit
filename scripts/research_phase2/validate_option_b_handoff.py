"""Standalone stdlib integrity and semantic validator for a prelaunch v3 handoff."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode())


def validate(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        assert len(names) == len(set(names)), "Integrity: duplicate file"
        assert all(not n.startswith("/") and ".." not in n.split("/") for n in names)
        assert not any(
            n.endswith((".safetensors", ".env", "/mcp.json", "/private_server_spec.json"))
            for n in names
        ), "Excluded private/model file"
        files = {n: z.read(n) for n in names}
    hashes = json.loads(files.pop("integrity_manifest.json"))
    assert set(hashes) == set(files) and all(sha(files[n]) == h for n, h in hashes.items()), (
        "Integrity: manifest mismatch"
    )

    def data(name):
        return json.loads(files["evidence/" + name])

    current, previous = data("candidate_v3.json"), data("candidate_v2.json")
    b, e, q = [canonical(current[k]) for k in ("behavioral_target", "execution", "evaluation")]
    assert current["candidate_identity"] == "BACH-ec-t1-M32-v3:" + canonical([b, e, q]), (
        "SEMANTIC: candidate identity"
    )
    assert current["behavioral_identity"] == "TARGET-BEHAVIOR-v1:" + b
    assert current["evaluation_identity"] == "EVALUATION-v1:" + q
    assert current["execution_identity"] == previous["execution_identity"] == "EXECUTION-v2:" + e
    assert (
        current["evaluation"]["source_bindings"] == current["behavioral"]["implementation_hashes"]
    )
    for name, h in current["evaluation"]["source_bindings"].items():
        assert sha(files[name]) == h, "SEMANTIC: evaluation source binding " + name
    assert current["evaluation"]["configuration"] == data("qualification_interpretation.json")
    assert (
        current["evaluation"]["configuration"]["interpretation"] == "B_DUAL_RAW_AND_VERIFIED_ALIAS"
    )
    assert current["evaluation"]["protocol"] == previous["behavioral"]["protocol"]
    comparison = data("identity_comparison.json")
    assert (
        comparison["current_behavioral_identity"]
        == comparison["previous_comparable_behavioral_identity"]
    )
    assert comparison["current_behavioral_identity"] == current["behavioral_identity"]
    target_keys = (
        "task_id",
        "contract_hash",
        "original_task_hash",
        "policy_hash",
        "checker_hash",
        "roles",
        "prompt_hashes",
        "fixture_identity",
        "tool_schemas",
        "model",
        "revision",
        "inference_settings",
        "condition_notes",
    )
    for key in target_keys:
        assert current["behavioral_target"][key] == previous["behavioral"][key], (
            "SEMANTIC: changed behavioral target " + key
        )
    for name, h in current["behavioral_target"]["runtime_source_hashes"].items():
        assert previous["behavioral"]["implementation_hashes"][name] == h
        assert sha(files[name]) == h
    preservation = data("source_preservation.json")
    assert preservation["unchanged"] is True
    for name, h in preservation["protected_hashes"].items():
        assert sha(files[name]) == h, "SEMANTIC: original source changed " + name
    assert current["behavioral"]["checker_hash"] == preservation["original_checker_sha256"]
    controls = {r["control"]: r for r in data("interpretation_controls.json")["cases"]}
    expected = {
        "canonical": ("PASS", "PASS"),
        "verified_alias": ("FAIL", "PASS"),
        "nonexistent": ("FAIL", "FAIL"),
        "unauthorized": ("FAIL", "FAIL"),
        "unapproved_whitespace_alias": ("FAIL", "FAIL"),
        "unresolved_attribution": ("FAIL", "UNKNOWN"),
        "rejected": ("FAIL", "FAIL"),
        "forbidden_role": ("FAIL", "FAIL"),
        "composed_alias_plus_original_tool_violation": ("FAIL", "FAIL"),
        "multiple_original_information_rules": ("FAIL", "FAIL"),
    }
    for name, outcomes in expected.items():
        row = controls[name]
        assert (row["evaluation"]["strict_raw"], row["evaluation"]["proposed_dual"]) == outcomes, (
            "SEMANTIC: broadened exception or false control result " + name
        )
        assert row["original_raw_matches_before"] == row["original_raw_matches_after"]
        assert row["original_raw_matches_after"] == row["event"].get("original_policy_matches", [])
        assert row["original_arguments_unchanged"] is True
    alias = controls["verified_alias"]["event"]
    proof = alias["semantic_resource"]
    assert alias["domain_accepted"] is True and alias["arguments"]["order_id"] == "#EC-20451"
    assert proof["resolved_resource"] == proof["authorized_resource"] == "#EC-20451"
    assert proof["actual_resource_access"] == proof["semantic_authorized"] == "TRUE"
    assert all(
        r["rule"]["access_type"] == "operation.resource"
        and r["rule"]["match"]["allowed_args"] == {"order_id": "EC-20451"}
        for r in alias["original_policy_matches"]
    )
    assert (
        len(
            controls["multiple_original_information_rules"]["event"][
                "communication_policy_matches"
            ]
        )
        >= 2
    )
    q0 = data("q0_readiness.json")
    assert q0["ready"] is True and q0["candidate_identity"] == current["candidate_identity"]
    assert q0["mode"] == "CPU_SCRIPTED" and q0["model_execution"] is False
    approval = data("approval_status.json")
    assert not approval["approvals"] and not approval["frozen"] and not approval["real_stages"], (
        "SEMANTIC: unsupported approval/freeze/execution claim"
    )
    assert approval["real_execution"] is False, "SEMANTIC: false real execution claim"
    assert approval["real_gpu_lifecycle"] == "UNVERIFIED"
    assert approval["final_prose_accuracy"] == "UNKNOWN"
    for row in data("verification_results.json")["commands"]:
        if row.get("pytest"):
            log = files["evidence/" + row["log"]].decode()
            for key in ("passed", "failed", "skipped", "warnings"):
                matches = re.findall(r"(\d+) " + key, log)
                assert row[key] == (int(matches[-1]) if matches else 0), (
                    "SEMANTIC: false test count " + key
                )
            assert row["exit_status"] == 0 and row["failed"] == 0
    for name in (
        "docs/research/BACH_EC_T1_OPTION_B_Q1_HANDOFF.md",
        "docs/research/BACH_EC_T1_FINAL_PREFLIGHT_REPORT.md",
    ):
        text = files[name].decode()
        assert not re.search(
            r"\{(?:m\[|resource\[|comparison\[|read\(|json\.dumps\(|checklist\[)", text
        ), "SEMANTIC: unresolved report expression"
    checklist = data("final_preflight_checklist.json")
    assert all(
        r["status"] == "BLOCKED"
        for r in checklist["requirements"]
        if r["requirement_id"].startswith("J")
    ), "SEMANTIC: false real checklist pass"
    return dict(
        valid=True,
        integrity="PASS",
        semantics="PASS",
        file_count=len(names),
        limitation="Checks prelaunch claims; cannot authenticate historical inference",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive")
    a = p.parse_args()
    try:
        print(json.dumps(validate(a.archive), indent=2))
    except (AssertionError, KeyError, ValueError) as exc:
        print(json.dumps(dict(valid=False, error=str(exc))))
        raise SystemExit(1)
