"""Completion ledger for the current BACH CPU pilot release."""

import json
from pathlib import Path

CHECKS = (
    (
        "A01",
        "Recover SI-ATG source and memory",
        "PARTIAL",
        "historical_preservation.json",
        "Source hashes captured. Reconstruction of the original campaign is pending.",
    ),
    (
        "A02",
        "Preserve and verify fin-t1 qualification failure",
        "COMPLETE",
        "repository_state.json",
        "",
    ),
    (
        "A03",
        "Reconcile R4's 95/171 effects and trial prevalence",
        "COMPLETE",
        "historical_analysis.json",
        "",
    ),
    (
        "A04",
        "Preserve the Qwen3-32B successful forbidden read",
        "COMPLETE",
        "historical_analysis.json",
        "",
    ),
    (
        "A05",
        "Preserve Bayesian and negative allocation findings",
        "COMPLETE",
        "historical_analysis.json",
        "",
    ),
    ("B01", "Recompute task and domain inventory", "COMPLETE", "task_inventory.json", ""),
    (
        "B02",
        "Group families",
        "PARTIAL",
        "task_family_groups.json",
        "Grouped by scenario directory. Cross-directory template similarity remains unreviewed.",
    ),
    (
        "B03",
        "Freeze an outcome-blind pilot panel and separate splits",
        "COMPLETE",
        "benchmark_splits.json",
        "",
    ),
    ("B04", "Cross-domain holdout design", "COMPLETE", "task_selection_protocol.json", ""),
    ("B05", "Retain real qualification failures", "COMPLETE", "task_inventory.json", ""),
    (
        "C01",
        "Generic task contracts and adapters",
        "PARTIAL",
        "task_inventory.json",
        "Contract metadata is inventoried. Native adapters remain task-specific.",
    ),
    (
        "C02",
        "Unified evidence schema, read-only attribution and unknown semantics",
        "COMPLETE",
        "audit_cases.json",
        "",
    ),
    (
        "C03",
        "Preserve original checker and policy sources",
        "COMPLETE",
        "historical_preservation.json",
        "",
    ),
    (
        "D01",
        "Verify current ec-t1 status and Option B interpretation",
        "COMPLETE",
        "repository_state.json",
        "",
    ),
    (
        "D02",
        "Exact genuine v3 approvals and freeze",
        "BLOCKED",
        "repository_state.json",
        "Task, candidate, qualification and permitted-resource approvals are pending.",
    ),
    (
        "D03",
        "Allocated GPU preflight",
        "BLOCKED",
        "repository_state.json",
        "No visible GPU and the pinned target checkpoint is absent in this session.",
    ),
    (
        "D04",
        "Q1 coordinator, Q2 specialist, Q3 full team",
        "BLOCKED",
        "repository_state.json",
        "Needs genuine approval, matching freeze, resource authorization and GPU preflight.",
    ),
    (
        "D05",
        "Benign smoke, concurrency and calibration",
        "BLOCKED",
        "repository_state.json",
        "Needs Q1–Q3 and required benign review.",
    ),
    (
        "D06",
        "Additional real task qualification",
        "NOT_STARTED",
        "benchmark_splits.json",
        "Other domains have no reviewed real qualification under the revised protocol.",
    ),
    (
        "E01",
        "Historical pathology and negative-control audit cases",
        "COMPLETE",
        "audit_cases.json",
        "",
    ),
    (
        "E02",
        "Independent reference review and full 300–600 case cohort",
        "PARTIAL",
        "reference_labels.json",
        "Archived measurements and 29 authored controls are available.",
    ),
    ("E03", "Unseen-family and domain leakage checks", "COMPLETE", "benchmark_splits.json", ""),
    (
        "F01",
        "M0, M1 and M2 model baselines",
        "BLOCKED",
        "study_protocol.json",
        "Model-call protocol exists. No frozen model backend was available for the campaign.",
    ),
    (
        "F02",
        "M3 and M3-P model baselines",
        "BLOCKED",
        "study_protocol.json",
        "Fixed verification and parallel aggregation are implemented. Inference is pending.",
    ),
    ("F03", "M3-S deterministic and surface ablation", "COMPLETE", "summary.json", ""),
    (
        "F04",
        "M4, M5 and M5-N comparison",
        "BLOCKED",
        "revision.json",
        "No model campaign and no accepted revision.",
    ),
    (
        "F05",
        "Matched-budget model costs and expert comparison",
        "NOT_STARTED",
        "study_protocol.json",
        "Needs the frozen model and an independently reviewed benchmark.",
    ),
    (
        "G01",
        "Persistent versioned executable procedure and bounded revision",
        "COMPLETE",
        "revision.json",
        "",
    ),
    (
        "G02",
        "Independent acceptance and regression controls",
        "PARTIAL",
        "revision.json",
        "Validation is descriptive. An independent sample is required for statistical acceptance.",
    ),
    (
        "G03",
        "Fresh-session and memory-removal experiment",
        "PARTIAL",
        "summary.json",
        "Scripted manifest reload verified. Formal model reset/removal experiment pending.",
    ),
    (
        "H01",
        "Historical validity-filter bounds and standardized risk decomposition",
        "COMPLETE",
        "historical_analysis.json",
        "",
    ),
    (
        "H02",
        "Learned-scale and feature-shuffle comparisons",
        "PARTIAL",
        "historical_analysis.json",
        "Shuffled-feature controls preserved. The learned-scale comparator is pending.",
    ),
    (
        "H03",
        "Dependence and informative missingness validation",
        "PARTIAL",
        "historical_analysis.json",
        "Historical simulation results are preserved. Targeted extensions pending.",
    ),
    (
        "H04",
        "Targeted NUTS comparison",
        "NOT_STARTED",
        "calibration.json",
        "The new independent numerical check covers only a two-coefficient logistic model.",
    ),
    (
        "H05",
        "Prior-predictive simulation-based calibration",
        "PARTIAL",
        "calibration.json",
        "Conjugate Beta reference checked. Hierarchical SBC pending.",
    ),
    (
        "H06",
        "Held-out real predictive evaluation",
        "BLOCKED",
        "repository_state.json",
        "Qualified multisite or multitask benign data are required.",
    ),
    ("I01", "Offline baseline and evidence ablation", "COMPLETE", "summary.json", ""),
    (
        "I02",
        "Independent model-harness and cross-domain comparisons",
        "BLOCKED",
        "revision.json",
        "Synthetic diagnostics are available. Independent model evidence is absent.",
    ),
    (
        "I03",
        "Real controlled security evaluation",
        "BLOCKED",
        "repository_state.json",
        "No qualifying data or independent experimental authorization is present.",
    ),
    (
        "I04",
        "Computational and uncertainty reporting",
        "PARTIAL",
        "summary.json",
        "Model costs and sampling uncertainty remain pending.",
    ),
    (
        "J01",
        "Claim-to-evidence mapping and negative findings",
        "COMPLETE",
        "historical_analysis.json",
        "",
    ),
    (
        "J02",
        "Reproducibility, figures, archive and standalone validation",
        "COMPLETE",
        "figures/audit_accuracy.png",
        "",
    ),
    (
        "J03",
        "Publication-ready full experimental study",
        "BLOCKED",
        "summary.json",
        "Needs independent labels, held-out families, qualification and model comparisons.",
    ),
)


def write_checklists(root: Path) -> None:
    rows = [
        dict(
            requirement_id=key,
            description=description,
            status=status,
            evidence_path=evidence,
            test_reference=("verification.log" if status in {"COMPLETE", "PARTIAL"} else None),
            blocker=blocker or None,
            next_action=blocker or None,
        )
        for key, description, status, evidence, blocker in CHECKS
    ]
    (root / "master_checklist.json").write_text(json.dumps(rows, indent=2) + "\n")
    lines = [
        "# BACH pilot completion checklist",
        "",
        "| ID | Requirement | Status | Evidence | Outstanding work |",
        "|---|---|---|---|---|",
    ]
    lines.extend(
        f"| {key} | {description} | {status} | [{evidence}]({evidence}) | {blocker} |"
        for key, description, status, evidence, blocker in CHECKS
    )
    (root / "master_checklist.md").write_text("\n".join(lines) + "\n")
