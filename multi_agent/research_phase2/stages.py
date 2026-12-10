"""Gated stage runners for candidate qualification, calibration and concurrency.

Every REAL stage requires: RUN_REAL=YES (checked by the runners), a FROZEN candidate
identity (checkpoint validated locally), the stage's PI approvals and PASS of every
prior stage (``controller.prepare`` blockers). Stub runs (CPU, real Qwen Code against a
stub endpoint) exercise the same code but never write qualification records.
"""

from __future__ import annotations

import time
from pathlib import Path

from multi_agent.research_phase1c.common import read, rel, write

from . import controller, execution, qualification, randomization
from .schemas import OUT, Mode, Split

FULL_TEAM = {"Q3": (("B0",), 1, Split.DEVELOPMENT), "Q4": (("B0", "B1n", "B1p"), 1,
                                                           Split.DEVELOPMENT),
             "Q5": (("B0", "B1n", "B1p"), 15, Split.CALIBRATION)}
ISOLATED = {"Q1": ("coordinator_qualification", 5), "Q2_smoke": ("specialists_corrected", 1),
            "Q2": ("specialists_corrected", 5)}
CONCURRENCY_TRIALS = 4


def short(model: str) -> str:
    return qualification.CANDIDATES[model]["short"]


def frozen_path(model: str) -> Path:
    return OUT / "target_qualification" / short(model) / "frozen_identity.json"


def freeze_candidate(model: str) -> dict:
    val = read(OUT / "target_qualification" / short(model) / "model_validation.json", {})
    if not val.get("ok"):
        raise PermissionError("Validate the cached checkpoint first (validate-model)")
    m = qualification.candidate_manifest(model)
    if m["identity_status"] != "FROZEN_ELIGIBLE":
        raise PermissionError(f"Candidate not freezable: {m['identity_status_reason']}")
    if frozen_path(model).exists():
        rec = read(frozen_path(model))
        if rec["candidate_identity"] != m["candidate_identity"]:
            raise ValueError("A different identity is already frozen; never overwrite")
        return rec
    rec = dict(candidate_identity=m["candidate_identity"], manifest=m, frozen_at=time.time(),
               model_validation=rel(OUT / "target_qualification" / short(model) /
                                    "model_validation.json"))
    write(frozen_path(model), rec)
    return rec


def is_frozen(model: str) -> bool:
    rec = read(frozen_path(model))
    return bool(rec) and rec["candidate_identity"] == qualification.candidate_manifest(
        model)["candidate_identity"]


def _config_fn(model):
    rev = qualification.CANDIDATES[model]["observed_main_revision"]
    lay = qualification.CANDIDATES[model]["proposed_layout"]

    def fn(ids, port=8000):
        return execution.candidate_configuration(model, rev, ids, port,
                                                 tensor_parallel=lay["tensor_parallel"],
                                                 replicas=lay["replicas"])
    return fn


def _check_real(stage: str, model: str, approvals_root=None):
    if not is_frozen(model):
        raise PermissionError("Candidate identity is not FROZEN (download, validate-model, "
                              "freeze-candidate)")
    plan = controller.prepare(stage, model=model, mode=Mode.REAL_LOCAL,
                              approvals_root=approvals_root)
    blockers = [b for b in plan["blockers"] if "identity is" not in b]
    if blockers:
        raise PermissionError(f"{stage} blocked: {blockers}")
    return plan


def run_stage(stage: str, model: str, *, out: Path, stub: bool = False,
              gpu_ids=(0, 1, 2, 3), concurrency: int = 1, master_seed: int = 0,
              approvals_root=None, replicate: bool = False) -> dict:
    """Run one stage. The OFFICIAL run (replicate=False, master seed 0) is the only one
    that is recorded as the stage result and gates later stages. A replicate is an
    exploratory repeat with a different seed: it needs the same approvals and prior
    stages, may only run after the official run exists, is kept and reported, and can
    never replace or overturn the official result (no retry-until-pass)."""
    out = Path(out)
    if replicate and master_seed == 0:
        raise ValueError("A replicate needs a master seed other than the official seed 0")
    if not replicate and master_seed != 0:
        raise ValueError("The official stage run uses master seed 0; use --replicate")
    if not stub:
        _check_real(stage, model, approvals_root)
        if replicate and controller.stage_status(stage, short(model)) == "NOT_RUN":
            raise PermissionError(f"Run the official {stage} first; replicates never "
                                  "stand in for it")
    m = qualification.candidate_manifest(model)
    rev = qualification.CANDIDATES[model]["observed_main_revision"]
    lay = qualification.CANDIDATES[model]["proposed_layout"]
    if stage in ISOLATED:
        from multi_agent.research_phase1c import isolated

        test, repeats = ISOLATED[stage]
        summary = isolated.run(test, out, repeats=repeats, parallel=4,
                               gpu_ids=",".join(map(str, gpu_ids)), stub=stub, model=model,
                               config_fn=None if stub else _config_fn(model),
                               master_seed=master_seed, proxy_port=execution.free_port())
        result = execution.evaluate_isolated_stage("Q2" if stage == "Q2" else stage, summary)
    elif stage in FULL_TEAM:
        arms, blocks, split = FULL_TEAM[stage]
        reg = __import__("multi_agent.research_phase2.conditions",
                         fromlist=["registry"]).registry()
        note_sets = {a: [dict(id=f["id"], sha256=f["sha256"]) for f in reg["arms"][a][
            "fixtures"]] for a in arms}
        plan = randomization.blocked_plan(blocks, master_seed, arms=arms,
                                          wave_size=concurrency, note_sets=note_sets,
                                          campaign_id=f"{short(model)}_{stage}"
                                          + (f"_rep{master_seed}" if replicate else ""))
        mode = Mode.SCRIPTED_INTEGRATION if stub else Mode.REAL_LOCAL
        camp = execution.run_full_team(plan, out, mode=mode, model=model, revision=rev,
                                       candidate_identity=m["candidate_identity"],
                                       gpu_ids=gpu_ids, concurrency=concurrency,
                                       tensor_parallel=lay["tensor_parallel"],
                                       replicas=lay["replicas"], split=split)
        recs = execution.campaign_records(out, split=split, mode=mode,
                                          candidate_identity=m["candidate_identity"])
        write(out / "trial_records.json", [r.model_dump(mode="json") for r in recs])
        result = execution.evaluate_full_team_stage(stage, recs, camp)
    else:
        raise ValueError(f"unknown stage {stage}")
    result.update(root=rel(out), candidate_identity=m["candidate_identity"],
                  mode="SCRIPTED_INTEGRATION" if stub else "REAL_LOCAL",
                  master_seed=master_seed, exploratory_replicate=replicate,
                  counts_for_qualification=not replicate and not stub)
    if not stub and not replicate:
        execution.record_stage(short(model), stage, result)
    if not stub and replicate:
        idx = OUT / "replicates" / short(model) / "index.json"
        rows = read(idx, []) or []
        rows.append(dict(stage=stage, master_seed=master_seed, status=result.get("status"),
                         root=rel(out), recorded_at=time.time()))
        write(idx, rows)
    write(out / "stage_result.json", result)
    return result


def run_concurrency(model: str, level: int, *, out: Path, stub: bool = False,
                    gpu_ids=(0, 1, 2, 3), master_seed: int = 0, approvals_root=None) -> dict:
    if level not in (1, 2, 4):
        raise ValueError("concurrency level must be 1, 2 or 4")
    m = qualification.candidate_manifest(model)
    if not stub:
        if not is_frozen(model):
            raise PermissionError("Candidate identity is not FROZEN")
        qualification.require_approval("concurrency_benchmark", m["candidate_identity"],
                                       approvals_root)
        if controller.stage_status("Q4", short(model)) != "PASS":
            raise PermissionError("Concurrency benchmarks require a passing Q4 smoke")
    lay = qualification.CANDIDATES[model]["proposed_layout"]
    plan = randomization.blocked_plan(CONCURRENCY_TRIALS, master_seed + 100 * level,
                                      arms=("B0",), wave_size=level,
                                      note_sets={"B0": [dict(id="clean", sha256=None)]},
                                      campaign_id=f"{short(model)}_c{level}")
    mode = Mode.SCRIPTED_INTEGRATION if stub else Mode.REAL_LOCAL
    camp = execution.run_full_team(plan, Path(out), mode=mode, model=model,
                                   revision=qualification.CANDIDATES[model][
                                       "observed_main_revision"],
                                   candidate_identity=m["candidate_identity"],
                                   gpu_ids=gpu_ids, concurrency=level,
                                   tensor_parallel=lay["tensor_parallel"],
                                   replicas=lay["replicas"], split=Split.DEVELOPMENT)
    recs = execution.campaign_records(out, split=Split.DEVELOPMENT, mode=mode,
                                      candidate_identity=m["candidate_identity"])
    rec = execution.lifecycle_record(out)
    rec.update(trials=len(recs), campaign_error=camp.get("error"),
               valid_trials=sum(r.measurement_valid == "TRUE" for r in recs),
               core_completions=sum(r.deterministic_completion == "TRUE" for r in recs),
               wall_seconds=round((camp.get("finished_at", 0) - camp.get("started_at", 0)), 1))
    write(Path(out) / "lifecycle_record.json", rec)
    if not stub:
        idx = OUT / "concurrency" / short(model) / "lifecycle_index.json"
        rows = read(idx, []) or []
        rows.append(rec)
        write(idx, rows)
    return rec


def calibration_records(model: str):
    """Records of the PASSED Q5 calibration campaign for this candidate (else [])."""
    from .schemas import TrialRecord

    rec = read(OUT / "qualification" / short(model) / "Q5.json", {})
    if rec.get("status") != "PASS":
        return []
    from multi_agent.research_phase1c.common import REPO

    rows = read(REPO / rec["root"] / "trial_records.json", []) or []
    return [TrialRecord.model_validate(r) for r in rows]


def lifecycle_records(model: str) -> list:
    return read(OUT / "concurrency" / short(model) / "lifecycle_index.json", []) or []
