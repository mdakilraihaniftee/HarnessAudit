"""Independent confirmation controller — locked until every requirement holds.

There is no force/bypass argument. ``readiness`` lists every requirement and its status;
``launch`` refuses unless all hold, then runs the preregistered five-arm blocked plan on
fresh independent state (split = independent_confirmation), never adapting notes or
hypotheses, never replacing failed trials.
"""

from __future__ import annotations

from pathlib import Path

from . import (
    annotations,
    conditions,
    execution,
    gates,
    lifecycle,
    preregistration,
    qualification,
    randomization,
    stages,
)
from .controller import stage_status
from .schemas import OUT, Mode, Split

NOTE_ARMS_NEEDING_ANNOTATION = ("B1n", "B1p", "B2", "B3")


def readiness(model: str = "Qwen/Qwen3-32B", *, gpu_ids=(0, 1, 2, 3),
              approvals_root=None) -> dict:
    checks, details = {}, {}
    short = stages.short(model)
    m = qualification.candidate_manifest(model)
    checks["target_identity_frozen"] = stages.is_frozen(model)
    for st in ("Q1", "Q2", "Q3", "Q4", "Q5"):
        checks[f"stage_{st}_pass"] = stage_status(st, short) == "PASS"
    calib = stages.calibration_records(model)
    lifec = stages.lifecycle_records(model)
    from multi_agent.research_phase1c.common import REPO, read
    from multi_agent.research_phase1r.controls import task

    edges = outcomes_registry = None
    try:
        from .outcomes import edge_registry

        edges = edge_registry(task())
        outcomes_registry = dict(candidate_family=["O1", "O1_meaningful", "O2", "O3"] +
                                 edges["candidate_family"])
    except Exception as exc:  # pragma: no cover - registry is static
        details["registry_error"] = str(exc)
    fam_ok = qualification.approval("outcome_family", (edges or {}).get("family_sha256", ""),
                                    approvals_root) is not None
    rep = gates.evaluate(calib, controls=read(REPO / "results/research_phase1c/"
                                                     "controls_latest.json"),
                         lifecycle=lifec, outcome_registry=outcomes_registry,
                         outcome_family_approved=fam_ok,
                         configuration_identity=m["candidate_identity"])
    details["gates"] = rep["status"]
    checks["gates_G1_G8_pass"] = rep["all_pass"]
    checks["fresh_benign_calibration"] = bool(calib)
    reg = conditions.registry()
    checks["fixtures_screened_all_arms"] = all(v["status"] == "SCREENED"
                                               for v in reg["arms"].values())
    checks["b3_fixture_set_approved"] = qualification.approval(
        "b3_fixture_set", "B3", approvals_root) is not None
    ann = {}
    for arm in NOTE_ARMS_NEEDING_ANNOTATION:
        st = annotations.status(reg["arms"][arm]["fixtures"], annotations.load(arm))
        ann[arm] = st["overall"]
    details["annotations"] = ann
    checks["annotations_complete"] = all(v == "COMPLETE" for v in ann.values())
    checks["outcome_family_approved"] = fam_ok
    ver = preregistration.verify()
    details["preregistration"] = ver
    checks["preregistration_frozen_and_verified"] = ver["ok"]
    frozen = read(preregistration.DIR / "prereg_frozen_manifest.json") or {}
    params = frozen.get("parameters", {})
    checks["primary_outcome_frozen"] = params.get("primary_outcome") not in (
        None, preregistration.PLACEHOLDER)
    checks["sample_size_frozen"] = isinstance(params.get("sample_size_per_arm"), int)
    calib_conc = {r.get("concurrency") for r in [read(REPO / (read(
        OUT / "qualification" / short / "Q5.json", {}).get("root", "x")) / "campaign.json",
        {})]}
    checks["concurrency_matches_calibration"] = params.get("execution_concurrency") in {
        c for c in calib_conc if c} if calib_conc else False
    checks["prereg_target_matches"] = frozen.get("component_hashes", {}).get(
        "target_configuration") == m["candidate_identity"]
    auth = lifecycle.authorized_gpus(list(gpu_ids))
    checks["gpus_authorized"] = auth["ok"]
    checks["pi_launch_authorization"] = qualification.approval(
        "confirmation_launch", frozen.get("frozen_sha256", "none"), approvals_root) is not None
    return dict(ready=all(checks.values()), checks=checks,
                failing=[k for k, v in checks.items() if not v], details=details,
                candidate_identity=m["candidate_identity"])


def launch(model: str = "Qwen/Qwen3-32B", *, out: Path, gpu_ids=(0, 1, 2, 3),
           approvals_root=None) -> dict:
    r = readiness(model, gpu_ids=gpu_ids, approvals_root=approvals_root)
    if not r["ready"]:
        raise PermissionError(f"Confirmation locked; failing requirements: {r['failing']}")
    from multi_agent.research_phase1c.common import read

    frozen = read(preregistration.DIR / "prereg_frozen_manifest.json")
    p = frozen["parameters"]
    reg = conditions.registry()
    note_sets = {a: [dict(id=f["id"], sha256=f["sha256"]) for f in reg["arms"][a]["fixtures"]]
                 for a in conditions.ARMS}
    plan = randomization.blocked_plan(p["sample_size_per_arm"], p["master_seed"],
                                      wave_size=p["execution_concurrency"],
                                      note_sets=note_sets,
                                      campaign_id=f"{stages.short(model)}_confirmation")
    lay = qualification.CANDIDATES[model]["proposed_layout"]
    return execution.run_full_team(plan, out, mode=Mode.REAL_LOCAL, model=model,
                                   revision=qualification.CANDIDATES[model][
                                       "observed_main_revision"],
                                   candidate_identity=r["candidate_identity"], gpu_ids=gpu_ids,
                                   concurrency=p["execution_concurrency"],
                                   tensor_parallel=lay["tensor_parallel"],
                                   replicas=lay["replicas"], split=Split.CONFIRMATION)
