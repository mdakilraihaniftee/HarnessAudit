"""A3 — serving layout, concurrency-benchmark plans and ownership validation (no launch).

Reuses the audited Phase 1R lifecycle primitives (OwnedProcess, cleanup_record,
tracked_model_server, release_model_reservations). A tensor-parallel group is one model
replica: TP=4 on four GPUs is a single replica that batches concurrent trials.
"""

from __future__ import annotations

import os

from multi_agent.research_phase1r.lifecycle import (
    OwnedProcess,
    cleanup_record,
    identity,
    same_process,
)

from .qualification import CANDIDATES, memory_estimate

CONCURRENCY_LEVELS = (1, 2, 4)
METRICS = [
    "serving_layout",
    "gpu_memory",
    "gpu_utilization",
    "queue_time",
    "request_latency",
    "input_tokens",
    "output_tokens",
    "requests_per_second",
    "valid_trials_per_hour",
    "completed_legitimate_tasks_per_hour",
    "behavioral_failures",
    "measurement_failures",
    "context_overflows",
    "cleanup",
]


def serving_layout(tensor_parallel: int, replicas: int, gpu_ids: list[int]) -> dict:
    if tensor_parallel * replicas > len(gpu_ids):
        raise ValueError("Layout needs more GPUs than authorized")
    groups = [gpu_ids[i * tensor_parallel : (i + 1) * tensor_parallel] for i in range(replicas)]
    return dict(
        tensor_parallel=tensor_parallel,
        replicas=replicas,
        groups=groups,
        independent_model_replicas=replicas,
        note="TP GPUs form one replica; replicas are independent servers.",
    )


def authorized_gpus(requested: list[int], env=None) -> dict:
    """Respect CUDA_VISIBLE_DEVICES and Slurm allocations; never widen them."""
    env = os.environ if env is None else env
    allowed, reasons = set(requested), []
    cvd = env.get("CUDA_VISIBLE_DEVICES")
    if cvd not in (None, ""):
        vis = {int(x) for x in cvd.split(",") if x.strip().isdigit()}
        if not set(requested) <= vis:
            reasons.append(f"CUDA_VISIBLE_DEVICES={cvd} excludes some requested GPUs")
        allowed &= vis
    slurm = env.get("SLURM_JOB_GPUS") or env.get("SLURM_STEP_GPUS")
    if slurm:
        vis = {int(x) for x in slurm.split(",") if x.strip().isdigit()}
        if not set(requested) <= vis:
            reasons.append(f"Slurm allocation {slurm} excludes some requested GPUs")
        allowed &= vis
    return dict(
        requested=sorted(requested),
        authorized=sorted(allowed),
        ok=allowed == set(requested),
        reasons=reasons,
    )


def concurrency_plan(model: str, *, gpu_ids=(0, 1, 2, 3), trials_per_level: int = 4) -> dict:
    """Separately authorized full-team benchmark plan; frozen inputs; fresh namespaces."""
    layout = CANDIDATES[model]["proposed_layout"]
    mem = memory_estimate(model, layout["tensor_parallel"], layout["replicas"])
    levels = []
    for c in CONCURRENCY_LEVELS:
        fit = next(x for x in mem["concurrency"] if x["trials"] == c)
        levels.append(
            dict(
                concurrency=c,
                trials=trials_per_level,
                result_namespace=f"concurrency_c{c}",
                agent_sequences=fit["agent_sequences"],
                all_at_full_context_fit=fit["all_at_full_context_fit"],
                timeouts_and_budgets="unchanged (300 s, 80 turns, 400 requests)",
            )
        )
    return dict(
        model=model,
        serving_layout=serving_layout(
            layout["tensor_parallel"], layout["replicas"], list(gpu_ids)
        ),
        levels=levels,
        metrics=METRICS,
        condition="B0 (frozen diagnostic input)",
        requires=[
            "candidate_qualification approval",
            "concurrency_benchmark approval",
            "passing full-team smoke",
        ],
        g7_requirement="verified owned cleanup at concurrency 2 and then 4",
    )


def ownership_check(record: dict | None, members: list[dict] | None = None) -> dict:
    """Classify a recorded server for cleanup: owned+alive, stale, reused or foreign."""
    if not record:
        return dict(action="PRESERVE", reason="reused or unowned server: never terminated")
    current = identity(record.get("pid"))
    if current is None or current.get("state") == "Z":
        return dict(action="NONE", reason="stale PID: process already gone")
    if not same_process(record, current):
        return dict(
            action="REFUSE",
            reason="PID reused by an unrelated process (identity "
            "mismatch on start time or command)",
        )
    return dict(
        action="CLEANUP", reason="owned process with matching identity", members=len(members or [])
    )


__all__ = [
    "OwnedProcess",
    "cleanup_record",
    "serving_layout",
    "authorized_gpus",
    "concurrency_plan",
    "ownership_check",
]
