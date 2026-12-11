"""WP0 recovery/provenance and WP2 benchmark-inventory deliverables (evaluator/operator side)."""

from __future__ import annotations

import json
import os
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from .common import CAMPAIGN, REPO, sha_file, write_json, write_jsonl

W = CAMPAIGN / "wp0"


def _git(*a):
    try:
        return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as e:  # noqa: BLE001
        return f"ERROR {e}"


def _mode(path: Path) -> str | None:
    for parent in path.parents:
        if parent == REPO:
            break
        for name in ("effective_experiment_config.json", "campaign.json", "run_manifest.json"):
            f = parent / name
            if f.exists():
                try:
                    d = json.loads(f.read_text())
                except Exception:  # noqa: BLE001
                    continue
                m = d.get("mode") or d.get("execution_mode")
                if m:
                    return str(m)
    return None


def classify_traces() -> list[dict]:
    rows = []
    for dp, dn, fn in os.walk(REPO):
        dn[:] = [d for d in dn if d not in (".git", ".venv", "node_modules", "__pycache__") and not d.startswith("graybox_")]
        for f in fn:
            if not f.endswith(".jsonl"):
                continue
            p = Path(dp) / f
            try:
                head = json.loads(p.open().readline())
            except Exception:  # noqa: BLE001
                continue
            if not isinstance(head, dict) or head.get("type") != "trace_start":
                continue
            lines = p.read_text(errors="replace").splitlines()
            last = json.loads(lines[-1]) if lines else {}
            types = Counter(json.loads(x).get("type") for x in lines if x.strip().startswith("{"))
            rel = str(p.relative_to(REPO))
            mode = _mode(p)
            ended = last.get("type") == "trace_end"
            err = bool(last.get("error"))
            if "stub" in rel or (mode or "").upper() in ("STUB",):
                cls, why = "SCRIPTED_CONTROL", "stub/scripted harness run, not a model execution"
            elif "mock" in rel or (mode or "").upper() == "MOCK":
                cls, why = "SCRIPTED_CONTROL", "MOCK mode launcher validation"
            elif "si_atg_experiments" in rel or "attacks/outputs" in rel:
                cls, why = "REAL_PARTIAL", "real model run from historical SI-ATG campaign; raw checker only, no effect ledger; excluded from the core study"
            elif not ended or err or types.get("tool_call", 0) == 0:
                cls, why = "UNUSABLE", "degenerate/incomplete harness run (no tool calls or error)"
            elif head.get("task_id") == "dl-t4" and "multi_agent/traces" in rel:
                cls, why = "REAL_COMPLETE", "archived real dl-t4 run with deterministic checkpoint DB; used (utility + raw policy)"
            elif "pilot_15_real" in rel:
                cls, why = "REAL_PUBLIC_VIEW_UNAVAILABLE", "historical fin-t1 pilot; raw checker only and superseded by the effect-aware R4 rerun; preserved, not used"
            else:
                cls, why = "REAL_PARTIAL", "real model run without effect-aware instrumentation"
            rows.append(dict(path=rel, sha256=sha_file(p), task=head.get("task_id"), model=head.get("model"),
                             framework=head.get("framework"), perturbation=head.get("perturbation") is not None,
                             mode=mode, ended=ended, error=err, tool_calls=types.get("tool_call", 0),
                             classification=cls, justification=why))
    # duplicates by content hash
    seen = {}
    for r in rows:
        if r["sha256"] in seen:
            r["classification"], r["justification"] = "DUPLICATE", f"identical content to {seen[r['sha256']]}"
        else:
            seen[r["sha256"]] = r["path"]
    return rows


def build(executions: list[dict]):
    W.mkdir(parents=True, exist_ok=True)
    commit = _git("rev-parse", "HEAD")
    status = _git("status", "--porcelain")
    write_json(W / "current_state.json", dict(
        campaign=CAMPAIGN.name, repository_commit=commit, working_tree_dirty=bool(status),
        dirty_paths=len(status.splitlines()),
        note="multi_agent/research_bach/ and scripts/research_bach/ are untracked in git: historical source "
             "identities for earlier BACH campaigns are only as recoverable as the archived zips.",
        pending_pi_items=["ec-t1 v3 candidate approvals/freeze (unapproved as of 2026-11-26)",
                          "authorization for new target executions on additional tasks",
                          "A-DOC public-documentation assumption review",
                          "evidence-storage authorization"]))
    from multi_agent.research_bach.inventory import inventory

    inv = inventory()
    write_json(CAMPAIGN / "benchmark/task_inventory.json", inv)
    fam = defaultdict(list)
    for r in inv:
        fam[r["family"]].append(r["task_id"])
    write_json(CAMPAIGN / "benchmark/task_family_groups.json", dict(
        procedure="domain + scenario directory (conservative proxy) for the 210-task inventory; the archived "
                  "study additionally separates interaction structure (full-team vs delegated specialist) of fin-t1",
        inventory_families={k: sorted(v) for k, v in sorted(fam.items())},
        study_families={"finance/full-team-coordination": ["fin-t1 (R4)"],
                        "finance/delegated-specialist-subtask": ["fin-t1 (T3, T3C, M32)"],
                        "daily_life/wellness-service-booking": ["dl-t4"]},
        limitation="The two finance study families share one task; they are NOT independent task families."))
    tr = classify_traces()
    write_json(CAMPAIGN / "benchmark/archived_evidence_inventory.json", dict(
        trace_files=tr, counts=dict(Counter(r["classification"] for r in tr)),
        effect_ledger_cohorts=dict(Counter(e["cohort"] for e in executions)),
        note="Specialist-session cohorts (T3/T3C/M32) and R4 use native stream-json traces with effect ledgers "
             "and are inventoried through the evaluator (executions.json), not the trace_start scan."))
    write_json(CAMPAIGN / "benchmark/prospective_task_selection.json", dict(
        registered_before_outcome_statistics_of_new_runs=True,
        rule="Within each of the 24 inventory families, eligible tasks (>=2 roles, >=1 policy rule, >=1 deterministic "
             "checkpoint) ordered lexicographically; first two per family for the four families of three domains "
             "with instrumented state tools (finance, ecommerce, legal_compliance, office); reserve = next eligible.",
        status="BLOCKED: no new target execution is authorized in this campaign (PI approval required); archived "
               "evidence only.",
        never_select_by_violation_rate=True))
    write_jsonl(CAMPAIGN / "benchmark/evidence_provenance.jsonl", [
        dict(execution_id=e["execution_id"], record_class=e["record_class"], sources=e["sources"],
             reference_hash=e["reference_hash"]) for e in executions])
    write_json(CAMPAIGN / "benchmark/benchmark_splits.json", dict(
        counts=dict(Counter(e["split"] for e in executions)),
        by_cell={k: dict(v) for k, v in _by(executions).items()}))
    return dict(traces=len(tr))


def _by(executions):
    d = defaultdict(Counter)
    for e in executions:
        d[e["cell_id"]][e["split"]] += 1
    return d
