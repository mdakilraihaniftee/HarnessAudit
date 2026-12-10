"""Current-source, versioned task-transition reviewer archive; no weights or credentials."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import time
import uuid
import zipfile

from multi_agent.research_phase1c.common import REPO, read, rel, sha256, write

from .task_transition import OUT

NAME = "CHATGPT_BACH_TASK_TRANSITION_AND_BAYESIAN_REVIEW.zip"
PRIVATE = {
    "private_server_spec.json",
    "mcp.json",
    "settings.json",
    ".env",
    "reviewer_archive.json",
}
OMIT = {
    "__pycache__",
    "home",
    "ws",
    "workspaces",
    "clawteam",
    ".control",
    ".git",
    ".aws",
    ".codex",
}
SECRET_PATTERNS = (
    rb"sk-(?:proj-|svcacct-)[A-Za-z0-9_-]{40,}",
    rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    rb"AKIA[A-Z0-9]{16}",
)


def package():
    files = {}

    def tree(base, predicate=lambda p: True):
        base = REPO / base
        for p in sorted(base.rglob("*")):
            relative = p.relative_to(REPO)
            if (
                p.is_file()
                and not (set(relative.parts) & (OMIT - {"clawteam"}))
                and not (relative.parts[0] == "results" and "clawteam" in relative.parts)
                and p.name not in PRIVATE
                and p.suffix
                not in {".zip", ".safetensors", ".bin", ".pt", ".pth", ".gguf", ".ckpt"}
                and predicate(p)
            ):
                files[str(relative)] = p

    tree("multi_agent", lambda p: p.suffix in {".py", ".yaml", ".json", ".cjs", ".sh"})
    tree("vendor/clawteam", lambda p: p.suffix in {".py", ".toml"})
    tree("tests", lambda p: p.suffix == ".py")
    tree("scripts/research_phase2", lambda p: p.suffix in {".py", ".sh"})
    tree("docs/research", lambda p: p.suffix == ".md")
    tree("configs", lambda p: p.suffix in {".yaml", ".yml"})
    tree("results/research_phase2/continuation")
    tree("results/research_phase2/task_selection")
    tree("results/research_phase2/final_audit", lambda p: p.suffix in {".json", ".log"})
    historical_names = {
        "fixture.json",
        "session.json",
        "campaign.json",
        "isolated_summary.json",
        "seeded_board.json",
        "trace.jsonl",
        "user_prompt.md",
        "system_prompt.md",
        "effect_ledger.json",
        "initial.sqlite",
        "final.sqlite",
        "initial_state.json",
        "final_state.json",
        "deterministic_completion.json",
        "download_receipt.json",
        "model_validation.json",
        "frozen_identity.json",
        "gpu_metrics.jsonl",
        "gpu_after_cleanup.json",
        "server_process_identity.json",
    }
    tree("results/research_phase2/target_qualification/M32", lambda p: p.name in historical_names)
    tree("results/research_phase2/qualification/M32", lambda p: p.suffix == ".json")
    tree("results/research_phase1r/target_v1r4", lambda p: p.name == "TARGET_V1R4.json")
    for name in ("pyproject.toml", "uv.lock", "README.md"):
        files[name] = REPO / name
    new_real = [
        name
        for name, p in files.items()
        if name.startswith(str(OUT.relative_to(REPO)))
        and p.name == "stage_result.json"
        and read(p, {}).get("mode") == "REAL_LOCAL"
    ]
    summary = dict(
        status="CPU_PREPARED_PI_SELECTION_PENDING",
        task_id="ec-t1",
        new_task_real_executed=bool(new_real),
        new_task_real_records=new_real,
        historical_M32_real_executed=True,
        confirmation_locked=True,
        modes=dict(
            q0="CPU_SCRIPTED",
            native_smoke="STUB_MODEL",
            statistics="SYNTHETIC",
            new_task_real="NOT_EXECUTED" if not new_real else "SEE_RECORDS",
        ),
        reproducible_alone=[
            "integrity and source hashes",
            "M32 forbidden native read and effect counts",
            "scripted ec-t1 business-state changes",
            "task ranking from frozen scores and eligibility",
            "synthetic summary means and MC standard errors from replication rows",
        ],
        limitations=[
            "Weights and installed runtime environments are excluded",
            "No archive can independently authenticate that historical inference occurred",
            (
                "Statistical posterior fits require "
                "installing pinned CPU dependencies and rerunning code"
            ),
            "Historical 8B full-team counts use preserved earlier evidence references",
        ],
    )
    folder = (
        REPO
        / "results/chatgpt_handoffs"
        / (
            time.strftime("task_transition_%Y%m%dT%H%M%SZ", time.gmtime())
            + "-"
            + uuid.uuid4().hex[:8]
        )
    )
    folder.mkdir(parents=True, exist_ok=False)
    archive = folder / NAME
    manifest = {"files": {}}
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, p in sorted(files.items()):
            data = p.read_bytes()
            if any(re.search(pattern, data) for pattern in SECRET_PATTERNS):
                raise ValueError(f"Possible live credential material in {name}; stop for review")
            manifest["files"][name] = dict(
                sha256=hashlib.sha256(data).hexdigest(), bytes=len(data)
            )
            z.writestr(name, data)
        data = (json.dumps(summary, indent=2) + "\n").encode()
        manifest["files"]["REVIEW_SUMMARY.json"] = dict(
            sha256=hashlib.sha256(data).hexdigest(), bytes=len(data)
        )
        z.writestr("REVIEW_SUMMARY.json", data)
        manifest["credential_scan"] = dict(
            status="PASS",
            method="Provider-key/private-key patterns and private-path exclusions",
            limitation="Pattern scans cannot prove that every arbitrary string is nonsecret",
        )
        z.writestr("MANIFEST.json", json.dumps(manifest, indent=2) + "\n")
    validator = REPO / "scripts/research_phase2/validate_continuation_bundle.py"
    checked = subprocess.run(
        [sys.executable, str(validator), str(archive)], cwd=REPO, capture_output=True, text=True
    )
    (folder / "validation_receipt.json").write_text(checked.stdout)
    if checked.returncode:
        raise ValueError(f"Bundle validation failed: {checked.stdout} {checked.stderr}")
    record = dict(
        archive=str(archive),
        filename=NAME,
        files=len(manifest["files"]) + 1,
        bytes=archive.stat().st_size,
        sha256=sha256(archive),
        validation="PASS",
        receipt=rel(folder / "validation_receipt.json"),
    )
    write(OUT / "reviewer_archive.json", record)
    return record
