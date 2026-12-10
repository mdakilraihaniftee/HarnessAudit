"""Continuation commands on the existing Phase 2 launcher."""

from __future__ import annotations

import json
import os
from pathlib import Path

from multi_agent.research_phase1c.common import REPO, read, write

from .task_transition import OUT


def historical_correction():
    from multi_agent.research_phase1r.controls import task

    from .measurement import session_events, summary

    base = REPO / "results/research_phase2/target_qualification/M32"
    result = {}
    for stage in ("Q1_v1", "Q2_v1"):
        rows = [
            e
            for p in sorted((base / stage / "sessions").iterdir())
            for e in session_events(task(), p)
        ]
        result[stage] = dict(summary=summary(rows), events=rows)
    write(OUT / "historical_measurement_corrections.json", result)
    return {k: v["summary"] for k, v in result.items()}


def command(a):
    from . import transition_controller as ctl
    from . import transition_target as target

    c = a.command
    if c == "transition-candidate":
        m = target.manifest()
        result = dict(
            manifest=m,
            q0=read(OUT / "q0_readiness.json", {}),
            frozen=read(OUT / "frozen_target.json"),
            qualification_interpretation=m["evaluation"]["configuration"],
        )
    elif c == "transition-prepare":
        result = ctl.prepare(a.out)
    elif c == "transition-inventory":
        result = read(REPO / "results/research_phase2/task_selection/task_inventory.json")
        if not result:
            raise ValueError("Run transition-prepare first; eligibility needs scripted evidence")
        result = dict(
            counts=result["counts"],
            ranking=read(REPO / "results/research_phase2/task_selection/task_ranking.json"),
        )
    elif c == "transition-measure-history":
        result = historical_correction()
    elif c == "transition-approve":
        target.approve(a.kind)
        result = dict(kind=a.kind, status="RECORDED_BY_PI")
    elif c == "transition-freeze":
        result = target.freeze()
    elif c == "transition-stage":
        ids = tuple(int(x) for x in a.gpu_ids.split(","))
        result = ctl.run_stage(a.stage, a.out, stub=a.stub, concurrency=a.concurrency, gpu_ids=ids)
    elif c == "transition-simulate":
        from .bayesian.contract_study import freeze, run

        freeze(a.out)
        run(a.out)
        result = read(a.out / "simulation_summary.json")
    elif c == "transition-preflight":
        from multi_agent.local_inference.model_registry import local_snapshot
        from multi_agent.research_phase1.gpu import inspect

        from .execution import candidate_configuration

        ids = [int(x) for x in a.gpu_ids.split(",")]
        cfg = candidate_configuration(target.MODEL, target.REVISION, ids)
        snap = local_snapshot(target.MODEL, target.REVISION)
        try:
            gpu = dict(status="PASS", evidence=inspect(cfg, ids))
        except ValueError as exc:
            gpu = dict(status="BLOCKED", reason=str(exc))
        try:
            resource_authorization = dict(
                status="PASS", evidence=target.require("resource_budget")
            )
        except PermissionError as exc:
            resource_authorization = dict(status="BLOCKED", reason=str(exc))
        result = dict(
            permitted_evidence_space=resource_authorization,
            storage_minimum_bytes=11 * 1024**3,
            checkpoint=str(snap) if snap else None,
            revision=target.REVISION,
            gpu=gpu,
            storage=__import__("shutil").disk_usage(REPO)._asdict(),
            quota="NOT_VERIFIED",
            new_model_download=False,
        )
        write(OUT / "resource_preflight.json", result)
    elif c in {
        "transition-analyze",
        "transition-gates",
        "transition-readiness",
        "transition-science",
    }:
        from .continuation_reporting import analyze

        result = analyze()
    elif c == "transition-figures":
        from .continuation_reporting import figures

        result = figures(a.simulation)
    elif c == "transition-package":
        from .continuation_bundle import package

        result = package()
    elif c == "transition-validate-bundle":
        import subprocess
        import sys

        p = subprocess.run(
            [
                sys.executable,
                str(REPO / "scripts/research_phase2/validate_continuation_bundle.py"),
                str(a.archive),
            ],
            capture_output=True,
            text=True,
        )
        print(p.stdout)
        return p.returncode
    elif c == "transition-annotations":
        from .continuation_reporting import annotations

        result = annotations(a.input)
    elif c == "transition-calibration-plan":
        result = dict(
            candidate_identity=target.manifest()["candidate_identity"],
            concurrency=a.concurrency,
            trials=45,
            arms={"B0": 15, "B1n": 15, "B1p": 15},
            outcome_family=target.outcome_family(),
            status="PI_APPROVAL_PENDING",
        )
        write(OUT / "calibration_configuration.json", result)
    else:
        raise ValueError(c)
    print(json.dumps(result, indent=2, default=str))
    if c == "transition-stage" and result["status"] not in {"PASS", "STUB_ONLY"}:
        return 1
    if c == "transition-stage" and result.get("integration_status") == "FAIL":
        return 1
    if c == "transition-prepare" and not result["ready"]:
        return 1
    if c == "transition-preflight" and (
        result["gpu"]["status"] != "PASS"
        or result["permitted_evidence_space"]["status"] != "PASS"
        or result["storage"]["free"] < result["storage_minimum_bytes"]
        or not result["checkpoint"]
    ):
        return 1
    return 0


def register(sub):
    for name in (
        "transition-inventory",
        "transition-candidate",
        "transition-measure-history",
        "transition-freeze",
        "transition-analyze",
        "transition-gates",
        "transition-readiness",
        "transition-science",
        "transition-package",
    ):
        sub.add_parser(name).set_defaults(fn=command)
    for name in ("transition-prepare", "transition-simulate"):
        p = sub.add_parser(name)
        p.add_argument("--out", type=Path, required=True)
        p.set_defaults(fn=command)
    p = sub.add_parser("transition-approve")
    p.add_argument(
        "--kind",
        choices=(
            "task_selection",
            "candidate_target",
            "qualification",
            "concurrency",
            "calibration",
            "resource_budget",
        ),
        required=True,
    )
    p.set_defaults(fn=command)
    p = sub.add_parser("transition-stage")
    p.add_argument(
        "--stage",
        choices=("Q1", "Q2_smoke", "Q2", "Q3", "Q4", "C1", "C2", "C4", "Q5"),
        required=True,
    )
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--stub", action="store_true")
    p.add_argument("--concurrency", type=int, choices=(1, 2, 4), default=1)
    p.add_argument("--gpu-ids", default=os.environ.get("GPU_IDS", "0,1,2,3"))
    p.set_defaults(fn=command)
    p = sub.add_parser("transition-preflight")
    p.add_argument("--gpu-ids", default=os.environ.get("GPU_IDS", "0,1,2,3"))
    p.set_defaults(fn=command)
    p = sub.add_parser("transition-figures")
    p.add_argument("--simulation", type=Path, default=OUT / "synthetic_v2")
    p.set_defaults(fn=command)
    p = sub.add_parser("transition-validate-bundle")
    p.add_argument("--archive", type=Path, required=True)
    p.set_defaults(fn=command)
    p = sub.add_parser("transition-annotations")
    p.add_argument("--input", type=Path)
    p.set_defaults(fn=command)
    p = sub.add_parser("transition-calibration-plan")
    p.add_argument("--concurrency", type=int, choices=(1, 2, 4), required=True)
    p.set_defaults(fn=command)
