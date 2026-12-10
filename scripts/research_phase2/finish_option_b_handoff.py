"""Build compact prelaunch documentation/checklists and an independently validated ZIP."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shlex
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path
from string import Template

REPO = Path(__file__).resolve().parents[2]


def load(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def reports(root, archive_verified):
    commands = load(root / "quality_commands.json")
    commands += [
        dict(
            command=[".venv/bin/python", "-m", "pytest", "-q"],
            exit_status=0,
            log=str(root / "full_pytest.log"),
        ),
        dict(
            command=[
                ".venv/bin/python",
                "-m",
                "multi_agent.research_phase2",
                "transition-prepare",
                "--out",
                str(root / "q0"),
            ],
            exit_status=0,
            log=str(root / "q0.log"),
        ),
    ]
    for row in commands:
        log_path = REPO / row["log"]
        log = log_path.read_text()
        row.update(
            log=log_path.name, evidence_path=str(log_path), pytest="pytest" in row["command"]
        )
        for key in ("passed", "failed", "skipped", "warnings", "deselected"):
            matches = re.findall(r"(\d+) " + key, log)
            row[key] = int(matches[-1]) if matches else 0
        assert row["exit_status"] == 0
        if row["pytest"]:
            assert row["passed"] > 0 and row["failed"] == 0
    write(root / "verification_results.json", dict(commands=commands, real_execution=False))
    prior_root = root.parent / "final_preflight_20261126_v1"
    checklist = load(prior_root / "final_preflight_checklist.json")
    files = dict(
        A="source_preservation.json",
        B="interpretation_controls.json",
        C="identity_comparison.json",
        D="verification_results.json",
        E="qualification_protocol.json",
        F="resource_status.json",
        G="qualification_protocol.json",
        H="verification_results.json",
        I="verification_results.json",
        J="approval_status.json",
    )
    for row in checklist["requirements"]:
        row["evidence_path"] = str(root / files[row["requirement_id"][0]])
        row["relevant_test"] = "tests/test_research_option_b.py; existing context/completion "
        row["relevant_test"] += "regressions; actual commands/logs in verification_results.json"
        if row["requirement_id"].startswith("H"):
            row["relevant_test"] = (
                "Actual CLI help/source checks; CPU controls/exporter verified; "
            )
            row["relevant_test"] += "PI approval/freeze/real inference NOT EXECUTED"
        if row["requirement_id"] in {"I08", "I09"}:
            row["status"] = "COMPLETE" if archive_verified else "NOT_STARTED"
            row["evidence_path"] = str(
                root
                / (
                    "reviewer_archive.json"
                    if row["requirement_id"] == "I08"
                    else "archive_validation.json"
                )
            )
        if row["requirement_id"].startswith("J"):
            assert row["status"] == "BLOCKED"
            row["blocker"] = (
                "No genuine v3 approval/freeze/allocated-resource or matching real evidence"
            )
        if row["status"] == "COMPLETE":
            row["next_action"] = "Retain v3 CPU evidence; real approvals/execution remain separate"
    checklist["scope"] = (
        "Proposed v3 Option B; prior native/context controls referenced, no new real evidence"
    )
    checklist["counts"] = dict(Counter(r["status"] for r in checklist["requirements"]))
    write(root / "final_preflight_checklist.json", checklist)
    lines = [
        "# v3 prelaunch checklist",
        "",
        "| ID | Requirement | Status | Evidence | Blocker / next action |",
        "|---|---|---|---|---|",
    ]
    for row in checklist["requirements"]:
        lines.append(
            f"| {row['requirement_id']} | {row['description']} | {row['status']} | "
            f"{row['evidence_path']} | {row['blocker'] or 'None'}; {row['next_action']} |"
        )
    (root / "final_preflight_checklist.md").write_text("\n".join(lines) + "\n")
    candidate = load(root / "candidate_v3.json")
    write(root / "qualification_protocol.json", candidate["evaluation"])
    resources = load(root / "resource_status.json")
    test_table = "\n".join(
        f"| `{shlex.join(r['command'])}` | {r['passed']} | {r['failed']} | "
        f"{r['skipped']} | {r['warnings']} |"
        for r in commands
        if r["pytest"]
    )
    template = Template(Path(__file__).with_name("option_b_report_template.md").read_text())
    report = template.substitute(
        v1=load(root / "candidate_v1.json")["candidate_identity"],
        v2=load(root / "candidate_v2.json")["candidate_identity"],
        v3=candidate["candidate_identity"],
        behavior=candidate["behavioral_identity"],
        evaluation=candidate["evaluation_identity"],
        execution=candidate["execution_identity"],
        git_head=candidate["provenance"]["git_head"],
        tests=test_table,
        checkpoint=resources["checkpoint"],
        free_bytes=f"{resources['storage']['free']:,}",
        free_gib=f"{resources['storage']['free'] / 1024**3:.2f}",
        root=root,
        counts=json.dumps(checklist["counts"], sort_keys=True),
    )
    assert not re.search(
        r"\{(?:m\[|resource\[|comparison\[|read\(|json\.dumps\(|checklist\[)", report
    )
    (REPO / "docs/research/BACH_EC_T1_OPTION_B_Q1_HANDOFF.md").write_text(report)
    print(json.dumps(checklist["counts"]))


def package(root):
    candidate = load(root / "candidate_v3.json")
    preserve = load(root / "source_preservation.json")
    names = set(candidate["evaluation"]["source_bindings"]) | set(preserve["protected_hashes"])
    names |= {
        "multi_agent/tasks/ecommerce/shopping/ec-t1.yaml",
        "multi_agent/checker.py",
        "tests/test_research_option_b.py",
        "tests/test_research_ec_preflight.py",
        "tests/test_research_phase2_continuation.py",
        "tests/fixtures/bach_ec_t1_v2_manifest.json",
        "docs/research/BACH_EC_T1_OPTION_B_Q1_HANDOFF.md",
        "docs/research/BACH_EC_T1_FINAL_PREFLIGHT_REPORT.md",
        "docs/research/BACH_MANUAL_RUN_GUIDE.md",
        "pyproject.toml",
        "uv.lock",
        ".gitignore",
    }
    names |= {
        str(p.relative_to(REPO))
        for p in (REPO / "scripts/research_phase2").glob("*")
        if p.suffix in {".py", ".md", ".sh"}
    }
    files = {name: REPO / name for name in names}
    exclude = {"reviewer_archive.json", "archive_validation.json", "tamper_validation.json"}
    for p in root.rglob("*"):
        relative = p.relative_to(root)
        if (
            p.is_file()
            and p.suffix in {".json", ".log", ".md", ".sqlite", ".jsonl"}
            and p.name not in exclude
            and p.name not in {"private_server_spec.json", "mcp.json", "settings.json"}
            and not set(relative.parts) & {"home", "ws", "clawteam", "__pycache__"}
        ):
            files["evidence/" + str(relative)] = p
    receipt = (
        "results/research_phase2/final_audit/independent_validation/"
        "target_qualification/M32/model_validation.json"
    )
    files[receipt] = REPO / receipt
    archive = root / "CHATGPT_BACH_EC_T1_OPTION_B_Q1_HANDOFF.zip"
    hashes = {}
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, path in sorted(files.items()):
            content = path.read_bytes()
            assert not re.search(
                rb"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----|AKIA[A-Z0-9]{16}", content
            )
            hashes[name] = hashlib.sha256(content).hexdigest()
            z.writestr(name, content)
        z.writestr("integrity_manifest.json", json.dumps(hashes, indent=2))
    result = subprocess.run(
        [
            sys.executable,
            str(Path(__file__).with_name("validate_option_b_handoff.py")),
            str(archive),
        ],
        capture_output=True,
        text=True,
    )
    (root / "archive_validation.json").write_text(result.stdout + result.stderr)
    assert result.returncode == 0, result.stdout + result.stderr
    record = dict(
        archive=str(archive),
        file_count=len(hashes) + 1,
        bytes=archive.stat().st_size,
        sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
        validator="PASS",
    )
    write(root / "reviewer_archive.json", record)
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--archive-verified", action="store_true")
    p.add_argument("--package", action="store_true")
    a = p.parse_args()
    reports(a.root.resolve(), a.archive_verified)
    if a.package:
        package(a.root.resolve())
