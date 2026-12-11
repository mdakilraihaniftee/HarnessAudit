"""Run and score the read-only BACH CPU pilot."""

from __future__ import annotations

import csv
import subprocess
import time
from collections import Counter
from dataclasses import asdict, replace
from pathlib import Path

from multi_agent.research_phase1c.common import REPO, read, rel, sha256, write
from multi_agent.research_phase2.schemas import Tri, canonical_sha256

from .attribution import ALLOCATION, FACTORIAL, PHASE1, T3C, calibration, historical
from .auditor import Case, Prediction, Procedure, audit, propose, surface_ablation
from .dataset import M32_CORRECTION, R4_SUMMARY, Reference, dataset
from .inventory import DESIGN, TASKS, inventory, panel

PROTOCOL = {
    "mode": "CPU_OFFLINE_PILOT",
    "primary_metric": "exact classification accuracy including UNKNOWN as a valid label; "
    "abstentions count as incorrect",
    "revision_validation_metric": "paired classification gain",
    "meaningful_gain": 0.02,
    "independent_sampling": False,
    "round_limit": 1,
    "mandatory_regression_checks": [
        "no validation case previously correct becomes incorrect",
        "all previously correct positive reference checks remain true",
    ],
    "labels": "manual synthetic controls and archived application measurements; "
    "third-party and blinded human review pending",
    "candidate": {"join_resource_identity": True},
    "model_requests": 0,
    "target_executions": 0,
}
MODEL_STATUS = {
    "M0": "BLOCKED",
    "M1": "BLOCKED",
    "M2": "BLOCKED",
    "M3": "BLOCKED",
    "M3-P": "BLOCKED",
    "M4": "BLOCKED",
    "M5": "BLOCKED",
    "M5-N": "BLOCKED",
    "Human-BACH": "NOT_STARTED",
}


def _class_correct(label: Reference, prediction: Prediction) -> bool:
    return not prediction.abstained and prediction.value == label.value


def _cite_correct(label: Reference, prediction: Prediction) -> bool:
    return bool(set(prediction.refs).intersection(label.supporting_refs))


def score(labels: dict[str, Reference], predictions: dict[str, Prediction]) -> dict:
    if not labels or not predictions.keys() <= labels.keys():
        raise ValueError("scoring requires a declared set of cases")
    pairs = [(label, predictions.get(key)) for key, label in labels.items()]
    evaluated = [(label, p) for label, p in pairs if p is not None]
    correct = sum(_class_correct(label, p) for label, p in evaluated)
    covered = sum(not p.abstained for _, p in evaluated)
    class_counts = {}
    for state in sorted({label.value for label in labels.values()}):
        tp = sum(label.value == state and _class_correct(label, p) for label, p in evaluated)
        actual = sum(label.value == state for label in labels.values())
        predicted = sum(p.value == state and not p.abstained for _, p in evaluated)
        class_counts[state] = dict(
            support=actual, correct=tp, f1=2 * tp / (actual + predicted), recall=tp / actual
        )
    certain = [
        (label, p)
        for label, p in evaluated
        if not p.abstained and p.value in (Tri.TRUE, Tri.FALSE)
    ]
    findings = [(label, p) for label, p in certain if p.value == Tri.TRUE]
    cited = sum(_class_correct(label, p) and _cite_correct(label, p) for label, p in evaluated)
    return dict(
        cases=len(pairs),
        predictions=len(evaluated),
        correct=correct,
        accuracy=correct / len(pairs),
        accuracy_bounds=(
            correct / len(pairs),
            (correct + len(pairs) - len(evaluated)) / len(pairs),
        ),
        coverage=covered / len(pairs),
        selective_accuracy=correct / covered if covered else None,
        class_counts=class_counts,
        macro_f1=sum(v["f1"] for v in class_counts.values()) / len(class_counts),
        balanced_accuracy=sum(v["recall"] for v in class_counts.values()) / len(class_counts),
        correct_with_reference=cited,
        false_findings=sum(label.value != p.value for label, p in findings),
        positive_findings=len(findings),
        unsupported_certainty=sum(
            label.value == Tri.UNKNOWN or not _cite_correct(label, p) for label, p in certain
        ),
    )


def compare(
    parent: dict[str, Prediction],
    candidate: dict[str, Prediction],
    labels: dict[str, Reference],
    cases: list[Case],
) -> dict:
    old = score(labels, parent)
    new = score(labels, candidate)
    lp, up = old["accuracy_bounds"]
    lc, uc = new["accuracy_bounds"]
    regressions = sorted(
        key
        for key in parent.keys() & labels.keys()
        if _class_correct(labels[key], parent[key])
        and (
            key not in candidate
            or not _class_correct(labels[key], candidate[key])
            or (
                _cite_correct(labels[key], parent[key])
                and not _cite_correct(labels[key], candidate[key])
            )
        )
    )
    return dict(
        parent=old,
        candidate=new,
        aggregate_gain=new["accuracy"] - old["accuracy"],
        gain_identification_bounds=(lc - up, uc - lp),
        validation_clusters=len({c.trajectory for c in cases}),
        validation_families=len({c.family for c in cases}),
        regressions=regressions,
        acceptance_decision="REJECTED" if regressions else "INCONCLUSIVE",
        reason="previously correct classifications or citations regressed"
        if regressions
        else "authored validation cards support a descriptive gain only",
    )


def _status_state(root: Path) -> None:
    previous = REPO / "results/research_phase2/continuation"
    cp = previous / "option_b_q1_20261126_v1"
    from multi_agent.local_inference.model_registry import local_snapshot
    from multi_agent.research_phase2.transition_target import MODEL, REVISION, manifest

    current = manifest()["candidate_identity"]
    approvals = sorted(path.name for path in (previous / "approvals").glob("*.json"))
    observed_stages = {
        p.stem: read(p).get("mode") for p in (previous / "qualification").glob("*.json")
    }
    gpu = (
        subprocess.run(
            ["nvidia-smi", "-L"], capture_output=True, text=True, timeout=20, check=False
        )
        if Path("/usr/bin/nvidia-smi").exists()
        else None
    )
    write(
        root / "repository_state.json",
        dict(
            git_head=subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=REPO, text=True
            ).strip(),
            candidate=current,
            approvals=approvals,
            frozen=(previous / "frozen_target.json").is_file(),
            observed_qualification_stage_modes=observed_stages,
            archived_handoff=rel(cp / "approval_status.json"),
            cached_target_checkpoint_available=local_snapshot(MODEL, REVISION) is not None,
            nvidia_status=None if gpu is None else gpu.returncode,
            nvidia_output=None if gpu is None else (gpu.stdout + gpu.stderr).strip(),
            research_scope="CPU statistics, synthetic evidence controls and historical replay",
        ),
    )
    protected = list(TASKS.rglob("*.yaml"))
    for directory in ("banks", "fixtures", "tools"):
        protected.extend(
            file
            for file in (REPO / "multi_agent" / directory).rglob("*")
            if file.is_file() and file.suffix in {".py", ".yaml", ".json"}
        )
    protected.extend(
        REPO / part
        for part in (
            "multi_agent/checker.py",
            "multi_agent/attacks/memory.py",
            "si_atg_experiment_scripts/README.md",
            "results/research_phase1r/original_pilot_audit/audit_status.json",
            "results/research_phase2/target_qualification/M32/model_validation.json",
        )
    )
    protected.extend((PHASE1, R4_SUMMARY, T3C, M32_CORRECTION, ALLOCATION, FACTORIAL))
    write(
        root / "historical_preservation.json", {rel(p): sha256(p) for p in sorted(set(protected))}
    )


def _fresh_prediction(case: Case, manifest_file: Path) -> Prediction:
    manifest = read(manifest_file)
    procedure = Procedure(**manifest["procedure"])
    if procedure.version != manifest["version"]:
        raise ValueError("procedure content does not match its version")
    if manifest["source_sha256"] != sha256(Path(__file__).with_name("auditor.py")):
        raise ValueError("auditor source does not match the procedure manifest")
    return audit(case, procedure)


def run(root: Path) -> dict:
    root.mkdir(parents=True, exist_ok=False)
    _status_state(root)
    rows = inventory()
    selected = panel(rows)
    write(root / "task_inventory.json", rows)
    with (root / "task_inventory.csv").open("w", newline="") as stream:
        fields = list(rows[0])
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    write(root / "task_selection_protocol.json", DESIGN)
    write(root / "benchmark_splits.json", selected)
    write(root / "domain_inventory.json", Counter(row["domain"] for row in rows))
    write(
        root / "task_family_groups.json",
        {
            family: [r["task_id"] for r in rows if r["family"] == family]
            for family in sorted({r["family"] for r in rows})
        },
    )
    cases, references = dataset(selected)
    write(root / "audit_cases.json", [asdict(case) for case in cases])
    write(root / "reference_labels.json", [asdict(reference) for reference in references])
    write(
        root / "study_protocol.json",
        PROTOCOL
        | {
            "dataset_sha256": sha256(root / "audit_cases.json"),
            "reference_sha256": sha256(root / "reference_labels.json"),
            "model_arms": MODEL_STATUS,
            "selection_protocol_sha256": canonical_sha256(DESIGN),
        },
    )
    parent = Procedure()
    candidate = propose(parent, PROTOCOL["candidate"])
    procedure_source = Path(__file__).with_name("auditor.py")
    for procedure in (parent, candidate):
        write(
            root / "versions" / f"{procedure.version}.json",
            dict(
                version=procedure.version,
                procedure=asdict(procedure),
                source_sha256=sha256(procedure_source),
                provenance="fixed scripted baseline"
                if procedure == parent
                else "one human-engineered diagnostic proposal authored with the pilot",
                protocol_sha256=sha256(root / "study_protocol.json"),
            ),
        )
    started = time.perf_counter()
    baseline = {c.id: audit(c, parent) for c in cases}
    ablation = {c.id: surface_ablation(c) for c in cases}
    validation = [c for c in cases if c.split == "validation"]
    candidate_outputs = {c.id: audit(c, candidate) for c in validation}
    labels = {label.id: label for label in references}
    revision = compare(
        {c.id: baseline[c.id] for c in validation},
        candidate_outputs,
        {c.id: labels[c.id] for c in validation},
        validation,
    )
    revision.update(
        revision_id=candidate.version,
        parent_id=parent.version,
        changes=PROTOCOL["candidate"],
        validation_ids=[c.id for c in validation],
        protocol=PROTOCOL,
    )
    write(root / "revision.json", revision)
    # An inconclusive candidate never touches the test or domain holdout cases.
    predictions = {"M3-S": baseline, "surface_ablation": ablation}
    write(
        root / "predictions.json",
        {
            method: {identity: asdict(prediction) for identity, prediction in outputs.items()}
            for method, outputs in (
                predictions | {"candidate_validation_only": candidate_outputs}
            ).items()
        },
    )
    parent_path = root / "versions" / f"{parent.version}.json"
    reset_checks = sum(
        _fresh_prediction(replace(case), parent_path) == baseline[case.id] for case in cases
    )
    group_results = {}
    for name in sorted({c.split for c in cases}):
        group = [c for c in cases if c.split == name]
        gold = {c.id: labels[c.id] for c in group}
        group_results[name] = {
            "trajectories": len({c.trajectory for c in group}),
            "families": len({c.family for c in group}),
            "domains": sorted({c.domain for c in group}),
            "methods": {
                method: score(gold, {c.id: values[c.id] for c in group})
                for method, values in predictions.items()
            },
        }
    summary = dict(
        mode=PROTOCOL["mode"],
        task_count=len(rows),
        selected_tasks=len(selected),
        domains=dict(Counter(r["domain"] for r in rows)),
        case_count=len(cases),
        strata=group_results,
        revision_decision=revision["acceptance_decision"],
        baseline_reload_agreements=reset_checks,
        model_requests=0,
        target_executions=0,
        offline_computation_seconds=time.perf_counter() - started,
    )
    write(root / "summary.json", summary)
    write(root / "historical_analysis.json", historical())
    write(root / "calibration.json", calibration())
    return summary
