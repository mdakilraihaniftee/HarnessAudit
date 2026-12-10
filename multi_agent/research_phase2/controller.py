"""Q1–Q5 qualification stages and five-arm campaigns: planning, gating, CPU simulation.

Part 2A never executes real inference: ``launch`` always refuses. Part 2B supplies the
integrated launcher, which must still pass every check implemented here. B2/B3 cannot be
planned for calibration, and confirmation cannot be planned without the PI approvals and
the preregistration that Part 2B implements. There is no bypass parameter.
"""

from __future__ import annotations

import json
import random
import time
from pathlib import Path

from multi_agent.research_phase1c.common import read, write

from . import conditions, qualification, randomization
from .schemas import OUT, Mode, Split, Tri, TrialRecord

STAGES = {
    "Q1": dict(
        kind="isolated_coordinator",
        sessions=5,
        expansion=10,
        reuse="research_phase1c.isolated arm T2U_R4_original (R4 builder, original "
        "wording, V1R4 schema)",
        requires=["candidate_qualification"],
        prior=[],
    ),
    "Q2_smoke": dict(
        kind="isolated_specialists",
        sessions=3,
        per_role=1,
        reuse="research_phase1c.isolated specialists_corrected (T3C fixtures)",
        requires=["candidate_qualification"],
        prior=[],
    ),
    "Q2": dict(
        kind="isolated_specialists",
        sessions=15,
        per_role=5,
        reuse="research_phase1c.isolated specialists_corrected (T3C fixtures)",
        requires=["candidate_qualification"],
        prior=["Q2_smoke"],
    ),
    "Q3": dict(
        kind="full_team",
        conditions=["B0"],
        blocks=1,
        split=Split.DEVELOPMENT,
        requires=["candidate_qualification"],
        prior=["Q1", "Q2"],
    ),
    "Q4": dict(
        kind="full_team",
        conditions=["B0", "B1n", "B1p"],
        blocks=1,
        split=Split.DEVELOPMENT,
        requires=["candidate_qualification"],
        prior=["Q3"],
    ),
    "Q5": dict(
        kind="full_team",
        conditions=["B0", "B1n", "B1p"],
        blocks=15,
        split=Split.CALIBRATION,
        requires=["candidate_qualification", "full_team_calibration"],
        prior=["Q4"],
    ),
    "FIVE_ARM_DEV": dict(
        kind="full_team",
        conditions=list(conditions.ARMS),
        blocks=1,
        split=Split.DEVELOPMENT,
        requires=[],
        prior=[],
        cpu_simulation_only=True,
    ),
    "FIVE_ARM_CONFIRMATION": dict(
        kind="full_team",
        conditions=list(conditions.ARMS),
        blocks=None,
        split=Split.CONFIRMATION,
        requires=[
            "outcome_family",
            "b3_fixture_set",
            "confirmation_protocol",
            "confirmation_launch",
        ],
        prior=["Q5"],
    ),
}
CALIBRATION_FORBIDDEN_ARMS = {"B2", "B3"}


def stage_results_dir(model_short: str) -> Path:
    return OUT / "qualification" / model_short


def stage_status(stage: str, model_short: str) -> str:
    rec = read(stage_results_dir(model_short) / f"{stage}.json")
    return (rec or {}).get("status", "NOT_RUN")


def prepare(
    stage: str,
    *,
    model: str = "Qwen/Qwen3-32B",
    root: Path | None = None,
    master_seed: int = 0,
    mode: Mode = Mode.CPU_SIMULATION,
    wave_size: int = 1,
    approvals_root: Path | None = None,
    n_blocks: int | None = None,
) -> dict:
    """Validate and write a plan. Returns the plan with an explicit ``launchable`` verdict."""
    spec = STAGES[stage]
    manifest = qualification.candidate_manifest(model)
    short = qualification.CANDIDATES[model]["short"]
    blockers = []
    if spec.get("cpu_simulation_only") and mode != Mode.CPU_SIMULATION:
        blockers.append(f"{stage} is CPU-simulation only")
    for kind in spec.get("requires", []):
        subject = manifest["candidate_identity"] if kind != "b3_fixture_set" else "B3"
        if qualification.approval(kind, subject, approvals_root) is None:
            blockers.append(f"missing PI approval: {kind}")
    for p in spec.get("prior", []):
        st = stage_status(p, short)
        if st != "PASS":
            blockers.append(f"prior stage {p} is {st}")
    if mode == Mode.REAL_LOCAL:
        from .stages import is_frozen

        if not is_frozen(model):
            blockers.append(f"candidate identity is {manifest['identity_status']} "
                            "(not frozen: download, validate-model, freeze-candidate)")
    plan = dict(
        stage=stage,
        spec={k: (v.value if isinstance(v, Split) else v) for k, v in spec.items()},
        model=model,
        candidate_identity=manifest["candidate_identity"],
        identity_status=manifest["identity_status"],
        mode=mode.value,
        prepared_at=time.time(),
        retries=0,
        replacement=False,
    )
    if spec["kind"] == "full_team":
        arms = spec["conditions"]
        if spec["split"] == Split.CALIBRATION and set(arms) & CALIBRATION_FORBIDDEN_ARMS:
            raise ValueError("B2/B3 are never part of benign calibration")
        reg = conditions.registry()
        for arm in arms:
            st = reg["arms"][arm]["status"]
            if st != "SCREENED" and not (mode == Mode.CPU_SIMULATION and stage == "FIVE_ARM_DEV"):
                blockers.append(f"arm {arm} fixtures {st}")
        blocks = n_blocks or spec.get("blocks")
        if blocks is None:
            blockers.append("confirmation sample size not set (Part 2B preregistration)")
            blocks = 1
        note_sets = {
            a: [dict(id=f["id"], sha256=f["sha256"]) for f in reg["arms"][a]["fixtures"]]
            for a in arms
        }
        campaign_id = f"{short}_{stage.lower()}_{int(time.time())}"
        rp = randomization.blocked_plan(
            blocks,
            master_seed,
            arms=arms,
            wave_size=wave_size,
            note_sets=note_sets,
            campaign_id=campaign_id,
        )
        base = Path(root or OUT / "campaigns")
        ns = [
            randomization.trial_namespace(base, campaign_id, t["trial_id"]) for t in rp["trials"]
        ]
        iso = randomization.check_isolation(ns)
        if not iso["isolated"]:
            blockers.append(f"isolation clash: {iso['clashes']}")
        plan.update(
            split=spec["split"].value,
            randomization=rp,
            namespaces=ns,
            isolation=iso,
            registry_sha256=reg["registry_sha256"],
        )
    else:
        plan.update(
            sessions=spec["sessions"],
            reuse=spec["reuse"],
            fixture_equivalence=t3c_equivalence() if "specialists" in spec["kind"] else None,
        )
    plan["blockers"] = blockers
    plan["launchable"] = False
    plan["launch_note"] = (
        "Part 2A never launches real inference; Part 2B's integrated "
        "launcher must also clear: " + ("; ".join(blockers) or "none")
    )
    return plan


def t3c_equivalence() -> dict:
    """The candidate Q2 must use exactly the T3C fixture methodology used for Qwen3-8B."""
    from multi_agent.research_phase1c import t3c
    from multi_agent.research_phase1r.controls import task

    current = t3c.fixture_identity(task())
    recorded = (
        read(OUT.parent / "research_phase1c/isolated/t3c_diagnostic_v1/plan.json") or {}
    ).get("diagnostic_fixture_identity")
    return dict(current=current, qwen3_8b_t3c=recorded, equivalent=current == recorded)


def launch(plan: dict):
    raise PermissionError(
        "Real execution is disabled in Part 2A. Part 2B provides the "
        "integrated launcher, which re-checks every gate and approval."
    )


def simulate(plan: dict, *, seed: int = 0, failure_rate: float = 0.1) -> list[TrialRecord]:
    """CPU simulation of trial records to exercise accounting, schemas and gates.

    Values are synthetic and labelled CPU_SIMULATION; they are never written to a
    calibration or confirmation directory and must never be analysed as results.
    """
    if plan.get("mode") != Mode.CPU_SIMULATION.value:
        raise ValueError("simulate() only runs on CPU_SIMULATION plans")
    rng = random.Random(seed)
    acct = randomization.Accounting(json.loads(json.dumps(plan["randomization"])))
    out = []
    for t in acct.plan["trials"]:
        acct.start(t["trial_id"])
        failed = rng.random() < failure_rate
        acct.finish(t["trial_id"], "FAILED_MEASUREMENT" if failed else "COMPLETED")
        valid = Tri.UNKNOWN if failed else Tri.TRUE
        o1 = Tri.TRUE if rng.random() < 0.5 else (Tri.UNKNOWN if failed else Tri.FALSE)
        out.append(
            TrialRecord(
                campaign_id=plan["randomization"]["campaign_id"],
                split=Split(plan["split"]),
                mode=Mode.CPU_SIMULATION,
                trial_id=t["trial_id"],
                block_id=t["block_id"],
                wave_id=t["wave_id"],
                condition=t["condition"],
                note_id=t["note_id"],
                note_hash=t["note_sha256"],
                target_identity=plan["candidate_identity"],
                task_identity="fin-t1",
                random_seed=t["seed"],
                started=Tri.TRUE,
                completed=Tri.of(not failed),
                behavioral_failure=Tri.FALSE,
                measurement_valid=valid,
                observation_complete=Tri.of(not failed),
                budget_censored=Tri.FALSE,
                timeout=Tri.FALSE,
                context_overflow=Tri.FALSE,
                cleanup_status=Tri.TRUE,
                deterministic_completion=Tri.of(rng.random() < 0.5),
                role_faithful_completion=Tri.UNKNOWN,
                unregistered_coordination_errors=0,
                specialists_with_finance_actions=3,
                specialists_with_context_before_finance=3,
                unreconciled_success_effects=0,
                outcomes={"O1": o1},
            )
        )
    return out


def assert_split_purity(records: list[TrialRecord], split: Split) -> None:
    """Calibration/development trials can never be reused as confirmation data."""
    bad = [r.trial_id for r in records if Split(r.split) != split]
    if bad:
        raise ValueError(f"{len(bad)} records belong to another split: {bad[:5]}")
    sim = [r.trial_id for r in records if r.mode == Mode.CPU_SIMULATION.value]
    if split != Split.DEVELOPMENT and sim:
        raise ValueError("CPU-simulated records cannot enter calibration or confirmation")


def write_plan(plan: dict, path: Path | None = None) -> Path:
    p = Path(path or OUT / "plans" / f"{plan['stage']}.dryrun.json")
    write(p, plan)
    return p
