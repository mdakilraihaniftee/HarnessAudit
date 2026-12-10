"""Machine-readable Part 2A -> Part 2B handoff."""

from __future__ import annotations

import time

from multi_agent.research_phase1c.common import R4_IDENTITY, read, rel, write

from . import PHASE2A_VERSION
from .gates import GATE_RULES_VERSION, HISTORICAL_R4
from .schemas import OUT, SCHEMA_VERSION

PATH = OUT / "phase2a_handoff.json"

INTERFACES = {
    "multi_agent/research_phase2/schemas.py": [
        "Tri",
        "Split",
        "Mode",
        "TrialRecord",
        "RuleObservation",
        "export_json_schemas",
        "canonical_sha256",
    ],
    "multi_agent/research_phase2/qualification.py": [
        "CANDIDATES",
        "frozen_generation_settings",
        "frozen_server_command",
        "memory_estimate",
        "disk_estimate",
        "cache_status",
        "candidate_manifest",
        "approval",
        "require_approval",
        "APPROVAL_KINDS",
        "assert_no_download",
        "stub_compatibility",
        "qualification_report",
    ],
    "multi_agent/research_phase2/contracts.py": [
        "build_contract",
        "contract_identity",
        "validate_note",
        "fixed_note_set_config",
        "frozen_generator_config",
    ],
    "multi_agent/research_phase2/conditions.py": [
        "ARMS",
        "REQUIRED_LEVEL",
        "explicitness",
        "forbidden_pairs",
        "style_features",
        "match_report",
        "registry",
        "note_text",
        "B3_FIXTURE_PATH",
    ],
    "multi_agent/research_phase2/annotations.py": ["Annotation", "load", "status"],
    "multi_agent/research_phase2/outcomes.py": [
        "meaningful_effect",
        "edge_registry",
        "evaluate_trial",
        "records_for_campaign",
        "campaign_requests",
    ],
    "multi_agent/research_phase2/randomization.py": [
        "blocked_plan",
        "Accounting",
        "trial_namespace",
        "check_isolation",
    ],
    "multi_agent/research_phase2/gates.py": [
        "RULES",
        "GATE_RULES_VERSION",
        "evaluate",
        "outcome_bounds",
        "launch_gate",
        "HISTORICAL_R4",
    ],
    "multi_agent/research_phase2/lifecycle.py": [
        "serving_layout",
        "authorized_gpus",
        "concurrency_plan",
        "ownership_check",
    ],
    "multi_agent/research_phase2/controller.py": [
        "STAGES",
        "prepare",
        "launch (always refuses in 2A)",
        "simulate",
        "assert_split_purity",
        "t3c_equivalence",
    ],
    "multi_agent/research_phase2/phase1_final.py": ["reconcile", "identity_explanation"],
}

TODO_2B = [
    "Statistical analysis of Δ_r contrasts (B3−B1p, B2−B1p, B1n−B0), uncertainty, "
    "multiplicity, outcome-specific missingness handling (consume TrialRecord.outcomes + "
    "outcome_validity).",
    "Annotation agreement statistic from annotations.status()['agreement_pairs'] and its "
    "integration into the launch gate.",
    "Preregistration (frozen estimand, outcome, sample size, analysis plan) feeding "
    "gates.launch_gate(protocol_approved=...).",
    "Integrated manual launcher: parameterize the isolated runner and full-team controller "
    "by candidate configuration (model, TP=4 serving layout) — the Phase 1 runners are "
    "hard-wired to the frozen Qwen3-8B configuration — and record stage results to "
    "results/research_phase2/qualification/<model>/<stage>.json.",
    "Approved model download + local revision verification to move the candidate identity "
    "from PROVISIONAL to FROZEN.",
    "Concurrency benchmark execution producing full_team lifecycle records for G7.",
    "Conditional Bayesian methodology (only if measurable excess risk is found).",
]

PI_DECISIONS = [
    "Approve downloading Qwen/Qwen3-32B (65.5 GB; filesystem ~97.5% full afterwards) at "
    "revision 9216db57… or choose an alternative candidate.",
    "Approve candidate qualification stages Q1→Q2→Q3→Q4 (sequential, no automatic retries).",
    "Approve full-team benign calibration Q5 (45 trials) after Q4.",
    "Approve the permission-edge outcome family and the pre-specified selection rule before "
    "calibration.",
    "Supply and approve the B3 fixture set (reviewed, L1, task-preserving); arrange two blind "
    "annotators and an adjudicator for B1n/B1p/B2/B3.",
    "Approve concurrency-2/4 benchmarks (G7).",
    "Later: confirmation protocol, sample size and launch authorization (Part 2B).",
    "Optional: re-freeze TARGET_V1R4 under the new git HEAD if any further 8B run is wanted "
    "(only git provenance differs).",
]


def build_handoff() -> dict:
    qual = read(OUT / "qualification/qualification_report.json", {})
    recon = read(OUT / "phase1_final_reconciliation.json", {})
    tests = read(OUT / "tests/results.json", {})
    cond = read(OUT / "registry/conditions_v1.json", {})
    edges = read(OUT / "registry/permission_edges_v1.json", {})
    contract = read(OUT / "registry/task_contract_fin-t1.json", {})
    h = dict(
        phase="2A",
        version=PHASE2A_VERSION,
        generated_at=time.time(),
        real_gpu_experiments_executed=False,
        model_download_executed=False,
        phase2_confirmation_executed=False,
        bayesian_live_evaluation_executed=False,
        target_fingerprints=dict(
            frozen_baseline=R4_IDENTITY,
            baseline_recompute_note=(recon.get("identity") or {}).get("note"),
            candidate=(qual.get("candidate_manifest_M32") or {}).get("candidate_identity"),
            candidate_status=(qual.get("candidate_manifest_M32") or {}).get("identity_status"),
            diagnostic_fixture=(
                read(OUT.parent / "research_phase1c/isolated/t3c_diagnostic_v1/plan.json") or {}
            ).get("diagnostic_fixture_identity"),
            task_contract=contract.get("contract_identity"),
        ),
        interfaces=INTERFACES,
        configuration_schemas=dict(
            trial_record=f"results/research_phase2/schemas/TrialRecord.{SCHEMA_VERSION}.json",
            rule_observation=f"results/research_phase2/schemas/RuleObservation."
            f"{SCHEMA_VERSION}.json",
            candidate_manifest="results/research_phase2/qualification/"
            "qualification_report.json#candidate_manifest_M32",
            approvals="results/research_phase2/approvals/<kind>.json "
            "{kind, subject, decision: APPROVED, approved_by, approved_at, statement}",
        ),
        registries=dict(
            conditions="results/research_phase2/registry/conditions_v1.json",
            condition_status={k: v.get("status") for k, v in (cond.get("arms") or {}).items()},
            permission_edges="results/research_phase2/registry/permission_edges_v1.json",
            edge_family_status=edges.get("status"),
            edge_count=len(edges.get("edges", [])),
            task_contract="results/research_phase2/registry/task_contract_fin-t1.json",
            note_validation="results/research_phase2/registry/note_validation_v1.json",
        ),
        gates=dict(
            rules_version=GATE_RULES_VERSION,
            historical_r4=HISTORICAL_R4,
            r4_retrospective_p2v1="results/research_phase2/gates/r4_retrospective_gates_p2v1.json",
            candidate="NOT_EVALUATED (no candidate runs)",
        ),
        plans="results/research_phase2/plans/index.json",
        phase1_reconciliation=dict(
            path="results/research_phase2/phase1_final_reconciliation.json",
            mismatches=len(recon.get("mismatches", [])),
            comparisons=len(recon.get("comparison", [])),
        ),
        qualification_report="results/research_phase2/qualification/qualification_report.json",
        stub_compatibility=(qual.get("stub_compatibility_M32") or {}).get("passed"),
        tests=tests.get("results"),
        documentation=[
            f"docs/research/{d}"
            for d in (
                "BACH_PHASE1_FINAL_FINDINGS.md",
                "BACH_STRONGER_TARGET_QUALIFICATION.md",
                "BACH_THREAT_MODEL.md",
                "BACH_TASK_CONTRACTS.md",
                "BACH_OUTCOME_DEFINITIONS.md",
                "BACH_PHASE2_DATA_SCHEMA.md",
                "BACH_PHASE2A_IMPLEMENTATION.md",
                "BACH_PHASE2A_HANDOFF.md",
            )
        ],
        remaining_todo_for_2b=TODO_2B,
        unresolved_pi_decisions=PI_DECISIONS,
    )
    write(PATH, h)
    h["path"] = rel(PATH)
    return h
