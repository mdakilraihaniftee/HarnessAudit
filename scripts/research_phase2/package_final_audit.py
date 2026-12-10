#!/usr/bin/env python3
"""Create a clearly labelled partial audit bundle without weights or private specs."""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "results/research_phase2/final_audit/CHATGPT_BACH_PHASE2_FINAL_AUDIT.zip"
FILES = {}


def add(path):
    if path.is_file():
        FILES[str(path.relative_to(ROOT))] = path


def tree(relative, predicate=lambda p: True):
    for p in (ROOT / relative).rglob("*"):
        if p.is_file() and predicate(p):
            add(p)


def main():
    for directory in ("multi_agent/research_phase2", "multi_agent/research_phase1c",
                      "multi_agent/research_phase1r", "multi_agent/tasks/finance",
                      "scripts/research_phase2", "tests", "docs/research"):
        tree(directory, lambda p: p.suffix in {".py", ".yaml", ".sh", ".md"})
    for name in ("pyproject.toml", "uv.lock",
                 "results/research_phase1r/target_v1r4/TARGET_V1R4.json"):
        add(ROOT / name)
    tree("results/research_phase2/final_audit", lambda p: p.suffix in {".json", ".log"})
    for d in ("results/research_phase2/qualification/M32",
              "results/research_phase2/bayesian_simulation"):
        tree(d, lambda p: p.suffix in {".json", ".jsonl"})
    allowed = {"session.json", "campaign.json", "isolated_summary.json", "fixture.json",
               "seeded_board.json", "trace.jsonl", "user_prompt.md", "system_prompt.md",
               "effect_ledger.json", "initial.sqlite", "final.sqlite", "initial_state.json",
               "final_state.json", "deterministic_completion.json", "gpu_metrics.jsonl",
               "gpu_after_cleanup.json", "server_process_identity.json", "download_receipt.json",
               "frozen_identity.json", "model_validation.json"}
    for d in ("results/research_phase2/target_qualification/M32",
              "results/research_phase1c/isolated/t3c_diagnostic_v1"):
        tree(d, lambda p: p.name in allowed and not any(x in p.relative_to(ROOT).parts for x in
            ("home", "ws", "clawteam", "fixture_preflight")))
    manifest = {"status": "PARTIAL", "limitations": [
        "The contract-specific factorial study and independent validation are unfinished.",
        "Integrity and SQLite recomputation do not establish authenticity of execution.",
        "Weights, credentials, private server specs and full runtime environments are excluded."],
        "files": {}}
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(DEST, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, path in sorted(FILES.items()):
            data = path.read_bytes()
            manifest["files"][name] = hashlib.sha256(data).hexdigest()
            z.writestr(name, data)
        z.writestr("AUDIT_MANIFEST.json", json.dumps(manifest, indent=2) + "\n")
    print(DEST, DEST.stat().st_size, len(FILES) + 1,
          hashlib.sha256(DEST.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
