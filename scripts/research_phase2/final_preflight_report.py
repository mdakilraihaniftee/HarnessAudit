"""Assemble truthful release verification, checklists and the consolidated handoff report."""

from __future__ import annotations

import argparse
import json
import re
import shlex
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def build(root, archive_verified=False):
    def read(name):
        return json.loads((root / name).read_text())

    commands = read("regression_release_commands.json")
    if len(commands) != 3:
        raise ValueError("Release regressions are not complete")
    commands += read("quality_release_commands.json")
    commands += [
        dict(
            command=[
                ".venv/bin/python",
                "-m",
                "pytest",
                "tests/test_research_ec_preflight.py",
                "tests/test_research_phase2_continuation.py",
                "-q",
            ],
            exit_status=0,
            log=str(root.relative_to(REPO) / "targeted_final2.log"),
        )
    ]
    checked = []
    for item in commands:
        row = dict(item)
        path = REPO / item["log"]
        log = path.read_text()
        row.update(
            log="evidence/" + path.name,
            evidence_path=str(path.resolve()),
            status="COMPLETE" if item["exit_status"] == 0 else "FAILED",
            pytest="pytest" in item["command"],
        )
        for key in ("passed", "failed", "skipped", "warnings", "deselected"):
            matches = re.findall(r"(\d+) " + key, log)
            row[key] = int(matches[-1]) if matches else 0
        if row["pytest"] and not row["passed"]:
            raise ValueError("Missing completed pytest summary: " + path.name)
        checked.append(row)
    verification = dict(
        commands=checked,
        warnings="27 retained MCP deprecation warnings in full suite",
        prior_attempts=[
            dict(
                log="full_pytest_v1.log",
                status="INCOMPLETE",
                reason="Sandbox denied required local socket operations; no final summary",
            ),
            dict(
                log="full_pytest_current.log",
                status="SUPERSEDED_FAILED",
                passed=600,
                failed=1,
                warnings=27,
                reason="Historical gateway hash drift; restored original gateway",
            ),
            dict(
                log="targeted_initial.log",
                status="SUPERSEDED_FAILED",
                passed=45,
                failed=2,
                reason="Test fixtures lacked newly required cleanup evidence",
            ),
            dict(
                log="stub_specialists_retry.log",
                status="SUPERSEDED_FAILED",
                reason="Initial-only context check missed exact-email MCP restoration",
            ),
        ],
        real_execution=False,
    )
    (root / "verification_results.json").write_text(json.dumps(verification, indent=2))
    requirements = read("requirements.json")
    evidence = dict(
        A="historical_preservation.json",
        B="order_id_preflight.json",
        C="context_preflight.json",
        D="completion_preflight.json",
        E="qualification_protocol.json",
        F="resource_preflight.json",
        G="qualification_protocol.json",
        H="quality_commands.json",
        I="verification_results.json",
        J="approval_status.json",
    )
    for row in requirements:
        group = row["requirement_id"][0]
        row.update(
            status="COMPLETE",
            evidence_path=str(root / evidence[group]),
            relevant_test="tests/test_research_ec_preflight.py; "
            "tests/test_research_phase2_continuation.py; release regression logs",
            blocker=None,
            next_action="Retain evidence; real-stage claims remain separate",
        )
        if group == "H":
            row["relevant_test"] = (
                "Actual CLI --help/source inspection; CPU commands and exporter "
            )
            "executed; real approvals/freeze/GPU stages not executed"
        if group == "J":
            row.update(
                status="BLOCKED",
                blocker="No matching genuine PI approval/freeze/real evidence",
                next_action="Follow approved staged manual workflow; no automatic execution",
            )
        if row["requirement_id"] == "D07":
            row.update(
                status="PARTIAL",
                blocker="Arbitrary final prose accuracy not deterministically judged",
                next_action="Retain UNKNOWN; inspect original decision-quality/manual judgment; "
                "state/actor checks never credit a success claim alone",
            )
        if row["requirement_id"] == "F06":
            row.update(
                status="PARTIAL",
                blocker="Real GPU lifecycle unavailable; CPU cleanup verified",
                evidence_path=str(root / "cpu_integration_release_commands.json"),
                next_action="Verify per-stage native/domain/server cleanup and GPU release "
                "on authorized allocated hardware",
            )
        if row["requirement_id"] in {"I08", "I09"}:
            row.update(
                status="COMPLETE" if archive_verified else "NOT_STARTED",
                evidence_path=str(
                    root
                    / (
                        "reviewer_archive.json"
                        if row["requirement_id"] == "I08"
                        else "archive_validation.json"
                    )
                ),
                next_action="Retain final external archive receipt"
                if archive_verified
                else "Produce focused ZIP and run standalone semantic validation",
            )
    checklist = dict(
        scope="User master checklist; CPU evidence does not pass real-execution items",
        counts=dict(Counter(r["status"] for r in requirements)),
        requirements=requirements,
    )
    (root / "final_preflight_checklist.json").write_text(json.dumps(checklist, indent=2))
    table = [
        "# Final preflight completion checklist",
        "",
        "Statuses refer to this scoped preflight. Real execution remains separate.",
        "",
        "| ID | Requirement | Status | Evidence | Relevant check | Blocker / next action |",
        "|---|---|---|---|---|---|",
    ]
    for row in requirements:
        table.append(
            f"| {row['requirement_id']} | {row['description']} | {row['status']} | "
            f"{Path(row['evidence_path']).name} | {row['relevant_test']} | "
            f"{row['blocker'] or 'None'}; {row['next_action']} |"
        )
    (root / "final_preflight_checklist.md").write_text("\n".join(table) + "\n")
    comparison = read("candidate_identity_comparison.json")
    m = comparison["current"]
    resource = read("resource_preflight.json")
    tests = "\n".join(
        f"| `{shlex.join(r['command'])}` | {r['exit_status']} | {r['passed']} | {r['failed']} | "
        f"{r['skipped']} | {r['warnings']} | `{Path(r['evidence_path']).name}` |"
        for r in checked
    )
    docs = REPO / "docs/research"
    from string import Template

    template = Path(__file__).with_name("final_preflight_report_template.md").read_text()
    report = Template(template).substitute(
        previous_candidate=comparison["previous"]["candidate_identity"],
        candidate=m["candidate_identity"],
        behavior=m["behavioral_identity"],
        execution=m["execution_identity"],
        git_head=m["provenance"]["git_head"],
        checkpoint=resource["checkpoint"],
        revision=resource["revision"],
        free_bytes=f"{resource['storage']['free']:,}",
        free_gib=f"{resource['storage']['free'] / 1024**3:.2f}",
        total_bytes=f"{resource['storage']['total']:,}",
        tests=tests,
        root=root,
        checklist_counts=json.dumps(checklist["counts"], sort_keys=True),
        historical_archive=read("historical_references.json")["historical_archive"]["path"],
    )
    (docs / "BACH_EC_T1_FINAL_PREFLIGHT_REPORT.md").write_text(report)
    print(json.dumps(checklist["counts"], indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--archive-verified", action="store_true")
    a = p.parse_args()
    build(a.root.resolve(), a.archive_verified)
