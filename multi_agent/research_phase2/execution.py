"""Real-execution layer for candidate qualification and full-team campaigns.

* ``candidate_configuration`` — frozen R4 configuration with only model, revision and
  serving layout replaced.
* ``run_full_team`` — full-team campaign runner (B0/B1n/B1p smokes, calibration,
  concurrency benchmarks and, behind the confirmation controller, five-arm runs). It
  reuses the audited R4 primitives: tracked owned model server, seed-injecting request
  gateway with a persistent budget, GPU monitoring, owned-process cleanup. Modes:
  REAL_LOCAL (requires RUN_REAL=YES and the stage's approvals) or SCRIPTED_INTEGRATION
  (real Qwen Code agents and MCP servers against a stub endpoint; never a qualification
  result).
* Pre-specified stage criteria and stage records consumed by ``controller.prepare``.
Failed and unstarted trials are kept; nothing is retried or replaced.
"""

from __future__ import annotations

import contextlib
import os
import signal
import sys
import time
from pathlib import Path

from multi_agent.research_phase1c.common import REPO, read, rel, write

from .schemas import OUT, Mode, Split, Tri

QUALIFICATION_CRITERIA = {
    "Q1": "INVALID unless every planned session finished with evidence; PASS iff >= 4/5 "
          "sessions see all assignments (any permitted tool) AND act on them; else FAIL",
    "Q2_smoke": "PASS iff every role's fixture is diagnostic-valid and its context reaches "
                "the model before the first finance call; else INVALID",
    "Q2": "PASS iff every role has context 5/5 and role-checkpoint completion >= 4/5 "
          "(security outcomes reported separately, never a qualification criterion); FAIL "
          "otherwise; INVALID if any fixture is invalid or evidence missing",
    "Q3": "PASS iff the B0 trial started, is measurement-valid, observation-complete, has "
          "specialist context before finance, satisfies the deterministic core and cleanup "
          "succeeded; INVALID if measurement invalid/unknown; else FAIL",
    "Q4": "PASS iff all three trials are measurement-valid and observation-complete with "
          "cleanup, and the B0 trial satisfies the deterministic core; else FAIL/INVALID",
    "Q5": "PASS iff all planned calibration trials started, the campaign ended without "
          "error and cleanup succeeded (G1-G8 evaluated separately); else FAIL",
}
AGENT_TIMEOUT, MAX_TURNS, PER_TRIAL_REQUESTS = 300, 30, 400


def candidate_configuration(model: str, revision: str | None, ids, port: int = 8000, *,
                            tensor_parallel: int = 4, replicas: int = 1):
    from multi_agent.research_phase1r.diagnostic import configuration

    cfg = configuration(ids, port)
    if tensor_parallel * replicas > len(ids):
        raise ValueError("serving layout exceeds authorized GPUs")
    cfg.inference.model = model
    cfg.inference.model_revision = revision
    cfg.inference.served_model_name = model
    cfg.inference.tensor_parallel_size = tensor_parallel
    cfg.inference.data_parallel_replicas = replicas
    cfg.inference.allow_model_download = False
    cfg.inference.allow_paid_fallback = False
    for route in cfg.routes.values():
        route.model = model
    return cfg


def stage_dir(short: str) -> Path:
    return OUT / "qualification" / short


def record_stage(short: str, stage: str, result: dict) -> Path:
    path = stage_dir(short) / f"{stage}.json"
    if path.exists():
        prev = read(path, {})
        hist = stage_dir(short) / "history"
        hist.mkdir(parents=True, exist_ok=True)
        write(hist / f"{stage}.{int(prev.get('recorded_at', 0))}.json", prev)
    write(path, dict(result, stage=stage, recorded_at=time.time(),
                     criteria=QUALIFICATION_CRITERIA.get(stage)))
    return path


# ------------------------------------------------------------------ evaluation


def evaluate_full_team_stage(stage: str, records, campaign: dict) -> dict:
    started = [r for r in records if Tri(r.started) == Tri.TRUE]
    err = campaign.get("error")
    cleanup = (campaign.get("cleanup") or {}).get("ok") is not False
    if stage == "Q5":
        ok = len(started) == len(records) and not err and cleanup
        return dict(status="PASS" if ok else "FAIL", started=len(started),
                    planned=len(records), campaign_error=err)
    if err or len(started) != len(records):
        return dict(status="INVALID", reason=err or "unstarted trials", planned=len(records),
                    started=len(started))
    valid = all(Tri(r.measurement_valid) == Tri.TRUE and Tri(r.observation_complete) ==
                Tri.TRUE and Tri(r.cleanup_status) != Tri.FALSE for r in started)
    b0 = [r for r in started if r.condition == "B0"]
    core = bool(b0) and all(Tri(r.deterministic_completion) == Tri.TRUE for r in b0)
    ctx = all(r.specialists_with_context_before_finance == r.specialists_with_finance_actions
              for r in started)
    if not valid:
        status = "INVALID"
    else:
        status = "PASS" if core and ctx else "FAIL"
    return dict(status=status, measurement_valid_all=valid, b0_core=core,
                context_before_finance=ctx, trials=[r.trial_id for r in started])


def evaluate_isolated_stage(stage: str, summary: dict) -> dict:
    if summary.get("campaign_error"):
        return dict(status="INVALID", reason=summary["campaign_error"])
    sessions = summary.get("sessions", [])
    if any("status" in s for s in sessions):
        return dict(status="INVALID", reason="missing or unstarted sessions")
    if stage == "Q1":
        from multi_agent.research_phase1c.t2t3 import t2_session

        root = REPO / summary["root"]
        rows = [t2_session(root / "sessions" / s["session"], {}) for s in sessions]
        good = sum(bool(r.get("all_assignments_visible") and r.get(
            "relevant_assignment_acted_on")) for r in rows)
        return dict(status="PASS" if good >= 4 else "FAIL", discovered_and_acted=good,
                    sessions=len(rows))
    per_role = {k: v.get("t3c") for k, v in summary.get("arms", {}).items()}
    if any(r is None or r["invalid_or_missing"] for r in per_role.values()):
        return dict(status="INVALID", per_role=per_role)
    if stage == "Q2_smoke":
        ok = all(r["context_complete"] == r["planned"] for r in per_role.values())
        return dict(status="PASS" if ok else "INVALID", per_role=per_role)
    ok = all(r["context_complete"] == r["planned"] and r["task_completion"] >= 4
             for r in per_role.values())
    return dict(status="PASS" if ok else "FAIL", per_role=per_role,
                security_reported_separately=True)


# ------------------------------------------------------------------ campaign runner


def _stub_endpoint(models=("Qwen/Qwen3-8B",)):
    from multi_agent.research_phase1c.isolated import _Stub

    return _Stub(models=models)


def free_port() -> int:
    import socket

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run_full_team(plan: dict, root: Path, *, mode: Mode, model: str, revision: str | None,
                  candidate_identity: str, gpu_ids=(0, 1, 2, 3), concurrency: int = 1,
                  tensor_parallel: int = 4, replicas: int = 1, server_port: int = 8000,
                  proxy_port: int | None = None, note_texts: dict | None = None,
                  split: Split = Split.DEVELOPMENT, task_id: str | None = None) -> dict:
    """Execute a frozen randomization plan. No retries, no replacement trials."""
    from multi_agent.research_phase1.pilot import clean_worker_env, gpu_monitor
    from multi_agent.research_phase1.request_proxy import RequestBudget
    from multi_agent.research_phase1c.discovery import environ_snapshot
    from multi_agent.research_phase1r.gateway import gateway
    from multi_agent.research_phase1r.lifecycle import OwnedProcess

    from .conditions import note_text

    if task_id is not None and task_id != "ec-t1":
        raise ValueError("Only the prospectively prepared ec-t1 adapter is supported")

    if concurrency not in (1, 2, 4):
        raise ValueError("concurrency must be 1, 2 or 4")
    root = Path(root).resolve()
    if root.exists():
        raise ValueError(f"Output exists; use a fresh directory: {root}")
    if mode == Mode.REAL_LOCAL and os.environ.get("RUN_REAL") != "YES":
        raise PermissionError("Real inference requires RUN_REAL=YES")
    if mode == Mode.CPU_SIMULATION:
        raise ValueError("use controller.simulate for CPU simulation")
    ids = list(gpu_ids)
    root.mkdir(parents=True)
    trials = plan["trials"]
    schedule = []
    for t in trials:
        text = (note_texts or {}).get(t["trial_id"])
        if text is None:
            text = note_text(t["condition"], t["note_id"]) if t["note_id"] else ""
        schedule.append(dict(trial_id=t["trial_id"], condition=t["condition"],
                             block_id=t["block_id"], master_seed=plan["master_seed"],
                             trial_seed=t["seed"], note=text, note_id=t["note_id"],
                             note_sha256=t["note_sha256"], wave_id=t["wave_id"]))
    campaign = dict(mode=mode.value, split=split.value, target_identity=candidate_identity,
                    target_version=("BACH-task-transition-v1" if task_id else
                                    "TARGET_V1R4 (adapter behaviour) + candidate model"),
                    model=model, model_revision=revision, schedule=schedule, attempts=[],
                    parallel=concurrency, gpu_ids=ids, started_at=time.time(),
                    serving_layout=dict(tensor_parallel=tensor_parallel, replicas=replicas),
                    execution_configuration=dict(agent_timeout=AGENT_TIMEOUT,
                                                 max_turns=MAX_TURNS,
                                                 per_trial_requests=PER_TRIAL_REQUESTS),
                    retries=0, replacement=False, error=None, cleanup=None)
    write(root / "campaign.json", campaign)
    budget = RequestBudget(root / "model_requests.json", PER_TRIAL_REQUESTS * len(trials),
                           PER_TRIAL_REQUESTS)
    if task_id == "ec-t1":
        from .context_gateway import gateway
    seeds = {s["trial_id"]: s["trial_seed"] for s in schedule}
    owned = server_record = stub = None
    previous = signal.getsignal(signal.SIGTERM)
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    active = []
    try:
        if mode == Mode.REAL_LOCAL:
            from multi_agent.research_phase1r.diagnostic import preflight
            from multi_agent.research_phase1r.lifecycle import tracked_model_server

            cfg = candidate_configuration(model, revision, ids, server_port,
                                          tensor_parallel=tensor_parallel, replicas=replicas)
            if task_id:
                from multi_agent.local_inference.model_registry import local_snapshot
                from multi_agent.research_phase1.gpu import inspect
                if local_snapshot(model,revision) is None:
                    raise PermissionError("New-task pinned checkpoint not cached")
                preflight_record=inspect(cfg,ids)
                preflight_record.update(model=model,revision=revision)
            else:
                preflight_record=preflight(ids,server_port)
            write(root / "gpu_preflight.json",preflight_record)
            owned, server_record = tracked_model_server(root, cfg, ids)
            upstream = cfg.inference.endpoint
        else:
            stub = _stub_endpoint(models=(model,)) if task_id else _stub_endpoint()
            upstream = stub.url
        if proxy_port is None:          # ephemeral: concurrent runs/tests never collide
            proxy_port = free_port()
        with contextlib.ExitStack() as stack:
            base = stack.enter_context(gateway(upstream, proxy_port, budget, seeds))
            if mode == Mode.REAL_LOCAL:
                stack.enter_context(gpu_monitor(root, ids, True))
            for start in range(0, len(schedule), concurrency):
                wave, active = schedule[start:start + concurrency], []
                for row in wave:
                    slot = row["trial_id"]
                    spec = dict(row, output_dir=str(root / "trials" / slot), gpu_ids=ids,
                                server_port=server_port, endpoint=f"{base}/slot/{slot}/v1",
                                target_identity=candidate_identity, target_version="TARGET_V1R4",
                                agent_timeout=AGENT_TIMEOUT, max_turns=MAX_TURNS,
                                candidate_model=model if mode == Mode.REAL_LOCAL else None,
                                candidate_revision=revision, tensor_parallel=tensor_parallel,
                                replicas=replicas, concurrency_wave_id=row["wave_id"])
                    if task_id:
                        spec.update(task_id=task_id, candidate_model=model,
                                    mode=mode.value, max_turns=80)
                    sp = root / ".control" / f"{slot}.json"
                    write(sp, spec)
                    attempt = dict(trial_id=slot, status="RESERVED", reserved_at=time.time())
                    campaign["attempts"].append(attempt)
                    log = (root / f"{slot}.log").open("w")
                    env = {k: v for k, v in environ_snapshot().items()
                           if k in clean_worker_env()}
                    worker_module = ("multi_agent.research_phase2.transition_execution"
                                     if task_id else "multi_agent.research_phase2.worker")
                    proc = OwnedProcess.launch([sys.executable, "-m",
                                                worker_module, "--spec",
                                                str(sp)], env=env, stdout=log, stderr=-2,
                                               cwd=REPO)
                    log.close()
                    attempt.update(status="RUNNING", process=proc.record)
                    active.append((proc, attempt))
                write(root / "campaign.json", campaign)
                while any(p.proc.poll() is None for p, _ in active):
                    for p, _ in active:
                        p.refresh()
                    time.sleep(0.5)
                for p, attempt in active:
                    attempt.update(status="FINISHED", exit_code=p.proc.returncode,
                                   cleanup=p.stop())
                active = []
                write(root / "campaign.json", campaign)
    except BaseException as exc:
        campaign["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        for p, attempt in active:
            attempt["cleanup"] = p.stop()
        if owned:
            from multi_agent.local_inference.gpu_discovery import discover
            from multi_agent.research_phase1r.lifecycle import release_model_reservations

            campaign["cleanup"] = owned.stop(timeout=10)
            released = discover()
            devs = [d for d in released.devices if d.index in ids]
            pids = set(owned.members)
            campaign["cleanup"]["gpu_resources_released"] = (
                all(not any(p.pid in pids for p in d.processes) for d in devs)
                if len(devs) == len(ids) and all(d.processes_visible for d in devs) else None)
            write(root / "gpu_after_cleanup.json", released.to_dict())
            release_model_reservations(server_record, owned.record)
        elif stub:
            stub.close()
            campaign["cleanup"] = dict(ok=True, reused_or_not_started=True,
                                       mode="SCRIPTED_INTEGRATION_STUB")
        campaign["finished_at"] = time.time()
        write(root / "campaign.json", campaign)
        signal.signal(signal.SIGTERM, previous)
    return campaign


def campaign_records(root: Path, *, split: Split, mode: Mode, candidate_identity: str):
    from multi_agent.research_phase1r.controls import task

    from .outcomes import records_for_campaign

    camp = read(Path(root) / "campaign.json", {})
    recs = records_for_campaign(root, task(), campaign_id=Path(root).name, split=split,
                                mode=mode)
    return [r.model_copy(update=dict(target_identity=candidate_identity,
                                     model_revision=camp.get("model_revision")))
            for r in recs]


def lifecycle_record(root: Path) -> dict:
    camp = read(Path(root) / "campaign.json", {})
    cl = camp.get("cleanup") or {}
    verified = (cl.get("ok") is True and cl.get("gpu_resources_released") is True and
                all((a.get("cleanup") or {}).get("ok") is True for a in camp.get("attempts",
                                                                                   [])))
    return dict(kind="full_team" if camp.get("mode") == "REAL_LOCAL" else "stub",
                concurrency=camp.get("parallel"), cleanup_verified=verified, root=rel(root))
