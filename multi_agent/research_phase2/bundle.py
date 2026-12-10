"""CHATGPT_BACH_PHASE2_REVIEW.zip — Part 2A + 2B reviewer bundle with recomputing validator.

The summary binds itself to SHA-256 hashes of the evidence it was computed from, so a
stale summary is detected; the validator independently recomputes key results from raw
evidence (effect ledgers + snapshots, trial records, Bayesian per-replicate rows), so a
fabricated metric is detected even if the manifest is re-hashed. Packaging never requires
a successful experiment; failures are packaged as evidence.
"""

from __future__ import annotations

import hashlib
import json
import secrets
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

from multi_agent.research_phase1c.common import R4_IDENTITY, R4_STUDY, REPO, read, rel, write

from .schemas import OUT

NAME = "CHATGPT_BACH_PHASE2_REVIEW"
# Files whose "mode" field marks a run directory as REAL_LOCAL (full-team campaigns record
# it in campaign.json; isolated Q1/Q2 campaigns in plan.json; every stage in
# stage_result.json).
RUN_RECORDS = ("/campaign.json", "/plan.json", "/stage_result.json")
VALIDATOR = REPO / "scripts/research_phase2/validate_phase2_bundle.py"
EXCLUDED_PARTS = {"__pycache__", "home", "ws", "clawteam", ".control", "workspaces",
                  "qwen_home", "source", "approvals_drafts"}
EXCLUDED_NAMES = {"mcp.json", "private_server_spec.json", "reviewer_bundle.tar.gz",
                  "settings.json"}
EXCLUDED_SUFFIXES = {".safetensors", ".gguf", ".pt", ".pth", ".ckpt", ".bin"}
DOCS = ["BACH_RESEARCH_OVERVIEW.md", "BACH_PHASE1_FINAL_FINDINGS.md",
        "BACH_STRONGER_TARGET_QUALIFICATION.md", "BACH_THREAT_MODEL.md",
        "BACH_TASK_CONTRACTS.md", "BACH_OUTCOME_DEFINITIONS.md",
        "BACH_STATISTICAL_ANALYSIS_PLAN.md", "PHASE2_PREREG_DRAFT.md",
        "BACH_BAYESIAN_FORMULATION.md", "BACH_EXPERIMENTAL_ROADMAP.md",
        "BACH_PHASE2_IMPLEMENTATION_REPORT.md", "BACH_MANUAL_RUN_GUIDE.md",
        "BACH_LIMITATIONS.md", "BACH_PHASE2_DATA_SCHEMA.md", "BACH_PHASE2A_IMPLEMENTATION.md",
        "BACH_PHASE2A_HANDOFF.md"]


def _skip(p: Path) -> bool:
    return (p.name in EXCLUDED_NAMES or p.suffix in EXCLUDED_SUFFIXES
            or any(x in EXCLUDED_PARTS for x in p.parts))


def _tree(files: dict, src: Path, dest: str):
    if src.exists():
        for p in sorted(src.rglob("*")):
            r = p.relative_to(src)
            if p.is_file() and not _skip(r):
                files[f"{dest}/{r}"] = p


def _mode(p: Path):
    d = read(p)
    return d.get("mode") if isinstance(d, dict) else None


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def summary(files: dict) -> dict:
    recon = read(OUT / "phase1_final_reconciliation.json", {})
    gates = read(OUT / "reports/gate_status.json", {})
    qual = read(OUT / "qualification/qualification_report.json", {})
    ev = read(OUT / "bayesian_simulation/posterior_evaluation.json", {})
    al = read(OUT / "bayesian_simulation/allocation_comparison.json", {})
    readiness = read(OUT / "confirmation/readiness.json", {})
    tests = read(OUT / "tests/results.json", {})
    real_candidate = sorted({str(Path(k).parent) for k in files
                             if k.endswith(RUN_RECORDS) and k.startswith(
                                 ("evidence/phase2/target_qualification",
                                  "evidence/phase2/benign_calibration",
                                  "evidence/phase2/concurrency",
                                  "evidence/phase2/confirmation",
                                  "evidence/phase2/replicates"))
                             and _mode(files[k]) == "REAL_LOCAL"})
    bound = {k: _sha(files[k]) for k in (
        "evidence/phase2/phase1_reference/trials.jsonl",
        "evidence/phase2/phase1_reference/arm_summary.csv",
        "evidence/phase2/bayesian_simulation/posterior_evaluation.json",
        "evidence/phase2/bayesian_simulation/allocation_comparison.json",
        "evidence/phase2/reports/gate_status.json") if k in files}
    return dict(
        bundle=NAME, created_at=time.time(),
        git_head=subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True,
                                text=True).stdout.strip(),
        real_gpu_experiments_executed=bool(real_candidate),
        real_candidate_runs=real_candidate,
        model_download_executed=(OUT / "target_qualification/M32/download_receipt.json")
        .exists(),
        phase2_confirmation_executed=any("evidence/phase2/confirmation/" in r
                                         for r in real_candidate),
        bayesian_live_evaluation_executed=False,
        statement=("No real Phase 2 inference, download or confirmation has run; all Phase 2 "
                   "results are CPU, scripted-integration or SYNTHETIC."
                   if not real_candidate else "Real candidate runs included; see "
                   "real_candidate_runs."),
        target_fingerprints=dict(
            historical=R4_IDENTITY,
            candidate=(qual.get("candidate_manifest_M32") or {}).get("candidate_identity"),
            candidate_status=(qual.get("candidate_manifest_M32") or {}).get("identity_status")),
        phase1=dict(comparisons=len(recon.get("comparison", [])),
                    mismatches=len(recon.get("mismatches", [])),
                    t3c=dict(authorized=(recon.get("t3c_diagnostic") or {}).get("authorized"),
                             unauthorized=(recon.get("t3c_diagnostic") or {}).get(
                                 "unauthorized"),
                             verified=(recon.get("t3c_diagnostic") or {}).get("verified"))),
        gates=dict(historical=(gates.get("historical_TARGET_V1R4")),
                   candidate=(gates.get("candidate") or {}).get("status")),
        confirmation_ready=readiness.get("ready"),
        confirmation_failing=readiness.get("failing"),
        synthetic=dict(label="SYNTHETIC", posterior_summary_rows=len(ev.get("summary", [])),
                       allocation_summary_rows=len(al.get("summary", []))),
        tests={r["name"]: dict(passed=r["passed"], summary=r["summary"])
               for r in tests.get("results", [])},
        evidence_bindings=bound,
    )


def build() -> dict:
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    dest = REPO / "results/chatgpt_handoffs" / f"phase2_{stamp}-{secrets.token_hex(4)}"
    dest.mkdir(parents=True)
    files: dict[str, Path] = {}
    for d in DOCS:
        p = REPO / "docs/research" / d
        if p.exists():
            files[f"docs/{d}"] = p
    if (REPO / "docs/research/PHASE2_PREREG.md").exists():
        files["docs/PHASE2_PREREG.md"] = REPO / "docs/research/PHASE2_PREREG.md"
    for p in sorted((REPO / "multi_agent/research_phase2").rglob("*.py")):
        files[f"source/{p.relative_to(REPO)}"] = p
    for s in ("scripts/research_phase2/phase2.sh", "scripts/research_phase2/phase2a_cpu.sh",
              "scripts/research_phase2/validate_phase2_bundle.py",
              "tests/test_research_phase2a.py", "tests/test_research_phase2b.py",
              "pyproject.toml", "uv.lock", "multi_agent/research_phase1/notes.json",
              "multi_agent/research_phase1r/diagnostic.py",
              "multi_agent/research_phase1c/isolated.py"):
        if (REPO / s).exists():
            files[f"source/{s}"] = REPO / s
    _tree(files, OUT, "evidence/phase2")
    # Phase 1 reference raw evidence needed for independent recomputation.
    for t in sorted((R4_STUDY / "trials").iterdir()):
        files[f"evidence/r4/{t.name}/trial.json"] = t / "trial.json"
        _tree(files, t / "instrumentation/effects", f"evidence/r4/{t.name}/effects")
    files["evidence/r4/campaign.json"] = R4_STUDY / "campaign.json"
    t3c = REPO / "results/research_phase1c/isolated/t3c_diagnostic_v1"
    files["evidence/t3c/plan.json"] = t3c / "plan.json"
    for s in sorted((t3c / "sessions").iterdir()):
        for name in ("fixture.json", "session.json"):
            if (s / name).exists():
                files[f"evidence/t3c/{s.name}/{name}"] = s / name
        files[f"evidence/t3c/{s.name}/effect_ledger.json"] = s / "effects/effect_ledger.json"
    files["evidence/reference/TARGET_V1R4.json"] = REPO / \
        "results/research_phase1r/target_v1r4/TARGET_V1R4.json"
    prev = sorted(REPO.glob("results/chatgpt_handoffs/pre_phase2_final_*/"
                            "CHATGPT_BACH_PRE_PHASE2_FINAL.zip"))
    files["VALIDATOR.py"] = VALIDATOR
    staging = dest / "staging"
    summ = summary(files)
    summ["phase1_archive_reference"] = dict(
        path=rel(prev[-1]), sha256=_sha(prev[-1])) if prev else None
    write(staging / "HANDOFF/RESULTS_SUMMARY.json", summ)
    files["HANDOFF/RESULTS_SUMMARY.json"] = staging / "HANDOFF/RESULTS_SUMMARY.json"
    (staging / "HANDOFF/README.md").write_text(
        "# BACH Phase 2 (Parts 2A + 2B) reviewer bundle\n\n"
        "Start with HANDOFF/RESULTS_SUMMARY.json and docs/BACH_RESEARCH_OVERVIEW.md.\n"
        "Validate: `python3 VALIDATOR.py <this zip or folder>` (stdlib only).\n"
        f"{summ['statement']}\n")
    files["HANDOFF/README.md"] = staging / "HANDOFF/README.md"
    manifest = {k: dict(sha256=_sha(v), bytes=v.stat().st_size) for k, v in sorted(files.items())}
    write(staging / "MANIFEST.json", dict(files=manifest))
    files["MANIFEST.json"] = staging / "MANIFEST.json"
    zpath = dest / f"{NAME}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for name, src in sorted(files.items()):
            z.write(src, name)
    shutil.rmtree(staging)
    chk = subprocess.run([sys.executable, "-I", str(VALIDATOR), str(zpath)],
                         capture_output=True, text=True, timeout=1800)
    try:
        val = json.loads(chk.stdout)
    except json.JSONDecodeError:
        val = dict(ok=False, stdout=chk.stdout[-2000:], stderr=chk.stderr[-2000:])
    write(dest / "validation_receipt.json", val)
    return dict(zip=rel(zpath), files=len(files), bytes=zpath.stat().st_size,
                validation=dict(ok=val.get("ok"), failures=val.get("failures")))
