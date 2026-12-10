"""Focused immutable preflight archive, excluding model weights and private runtime files."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OMIT = {"__pycache__", "home", "ws", ".control", ".git", ".aws", ".codex"}
PRIVATE = {"private_server_spec.json", "mcp.json", "settings.json", "mcp_config.json", ".env"}
SECRET = (
    rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    rb"AKIA[A-Z0-9]{16}",
    rb"sk-(?:proj-|svcacct-)[A-Za-z0-9_-]{40,}",
)


def package(root):
    files = {}

    def add(path, name):
        if path.is_file() and not path.is_symlink():
            files[name] = path

    for path in (REPO / "multi_agent").rglob("*"):
        relative = path.relative_to(REPO)
        if (
            not set(relative.parts) & OMIT
            and path.suffix in {".py", ".yaml", ".json", ".cjs", ".sh"}
            and path.name not in PRIVATE
        ):
            add(path, str(relative))
    for directory in ("scripts/research_phase2", "tests"):
        for path in (REPO / directory).rglob("*"):
            if path.suffix in {".py", ".sh", ".md"} and not set(path.parts) & OMIT:
                add(path, str(path.relative_to(REPO)))
    for path in (REPO / "docs/research").glob("BACH_EC_T1*.md"):
        add(path, str(path.relative_to(REPO)))
    for name in (
        "BACH_MANUAL_RUN_GUIDE.md",
        "BACH_FIN_T1_CLOSURE.md",
        "BACH_READ_ONLY_MEASUREMENT_CORRECTION.md",
        "BACH_NEW_TASK_CONTRACT.md",
        "BACH_CONTINUATION_IMPLEMENTATION_REPORT.md",
    ):
        path = REPO / "docs/research" / name
        add(path, str(path.relative_to(REPO)))
    for name in ("pyproject.toml", "uv.lock"):
        add(REPO / name, name)
    for path in root.iterdir():
        if path.suffix in {".json", ".log", ".md", ".patch"} and path.name not in {
            "reviewer_archive.json",
            "archive_validation.json",
            "tamper_validation.json",
        }:
            add(path, "evidence/" + path.name)
    for directory in (
        "q0_current3",
        "stub_specialists_current3",
        "stub_C1_current3",
        "stub_C2_current3",
        "stub_C4_current3",
        "order_controls_release",
    ):
        for path in (root / directory).rglob("*"):
            relative = path.relative_to(root)
            if (
                not set(relative.parts) & (OMIT | {"clawteam", "coordination"})
                and path.name not in PRIVATE
                and path.suffix in {".json", ".jsonl", ".md", ".log", ".sqlite"}
            ):
                add(path, "evidence/" + str(relative))
    for name in (
        "q0_readiness.json",
        "candidate_target_manifest.json",
        "outcome_family.json",
        "annotation_fixture_manifest.json",
        "conditions.json",
        "selected_task_contract.json",
        "gate_status.json",
    ):
        path = root.parent / name
        # The focused gate report is distinct from the general continuation report.
        add(
            path,
            "evidence/"
            + ("continuation_gate_status.json" if name == "gate_status.json" else name),
        )
    receipt = (
        "results/research_phase2/final_audit/independent_validation/"
        "target_qualification/M32/model_validation.json"
    )
    add(REPO / receipt, receipt)
    archive = root / "CHATGPT_BACH_EC_T1_FINAL_PREFLIGHT.zip"
    hashes = {}
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, path in sorted(files.items()):
            content = path.read_bytes()
            if any(re.search(pattern, content) for pattern in SECRET):
                raise ValueError("Possible credential in " + name)
            hashes[name] = hashlib.sha256(content).hexdigest()
            z.writestr(name, content)
        z.writestr("integrity_manifest.json", json.dumps(hashes, indent=2))
    result = subprocess.run(
        [
            sys.executable,
            str(REPO / "scripts/research_phase2/validate_final_preflight.py"),
            str(archive),
        ],
        capture_output=True,
        text=True,
    )
    (root / "archive_validation.json").write_text(result.stdout + result.stderr)
    if result.returncode:
        raise ValueError("Archive semantic validation failed: " + result.stdout + result.stderr)
    record = dict(
        archive=str(archive),
        filename=archive.name,
        file_count=len(hashes) + 1,
        bytes=archive.stat().st_size,
        sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
        validator="PASS",
    )
    (root / "reviewer_archive.json").write_text(json.dumps(record, indent=2))
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(package(args.root.resolve()), indent=2))
