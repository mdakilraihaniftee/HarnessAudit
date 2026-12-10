"""Part 2B commands (registered on the Phase 2 CLI). Real-inference commands need
RUN_REAL=YES; --stub runs the same code against a CPU stub into a scratch directory and
never writes qualification records."""

from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path

from multi_agent.research_phase1c.common import REPO, read, rel, write

from .schemas import OUT


def _p(obj):
    print(json.dumps(obj, indent=2, default=str))


def _out(kind: str, model: str, name: str, tag: str, stub: bool) -> Path:
    if stub:
        return Path(tempfile.mkdtemp(prefix=f"phase2-stub-{name}-")) / "run"
    from .stages import short

    return OUT / kind / short(model) / f"{name}_{tag}"


def _real_guard(stub: bool):
    if not stub and os.environ.get("RUN_REAL") != "YES":
        raise SystemExit("Real inference: re-run with RUN_REAL=YES (or --stub for CPU)")


# ------------------------------------------------------------------ preparation


def cmd_audit_phase1(a):
    from .phase1_final import DEFAULT_PATH, reconcile
    from .reporting import phase1_reference

    r = reconcile(DEFAULT_PATH)
    ref = phase1_reference(OUT / "phase1_reference")
    _p(dict(mismatches=len(r["mismatches"]), comparisons=len(r["comparison"]),
            identity_explained=r["identity"]["only_git_and_env_provenance_differ"],
            phase1_reference=ref["out"]))
    return 0 if not r["mismatches"] else 1


def cmd_validate_contracts(a):
    from .__main__ import cmd_registries

    return cmd_registries(a)


def cmd_inspect_cache(a):
    from .qualification import CANDIDATES, cache_status

    _p({m: cache_status(m) for m in CANDIDATES})
    return 0


def cmd_download(a):
    from .download import download

    _p(download(a.model))
    return 0


def cmd_validate_model(a):
    from .download import validate

    r = validate(a.model, hash_blobs=not a.no_hash)
    _p(r)
    return 0 if r["ok"] else 1


def cmd_freeze_candidate(a):
    from .stages import freeze_candidate

    r = freeze_candidate(a.model)
    _p(dict(candidate_identity=r["candidate_identity"], frozen_at=r["frozen_at"]))
    return 0


# ------------------------------------------------------------------ qualification


def cmd_stage(a):
    from .stages import run_stage

    stage = {"qualify-coordinator": "Q1", "qualify-specialist-smoke": "Q2_smoke",
             "qualify-specialists": "Q2", "smoke-b0": "Q3", "smoke-benign": "Q4",
             "calibrate-benign": "Q5"}[a.command]
    _real_guard(a.stub)
    kind = "benign_calibration" if stage == "Q5" else "target_qualification"
    if a.replicate:
        kind = "replicates"
    out = _out(kind, a.model, stage, a.tag, a.stub)
    if out.exists():
        raise SystemExit(f"Refusing to reuse {out}; set --tag")
    r = run_stage(stage, a.model, out=out, stub=a.stub,
                  gpu_ids=[int(x) for x in a.gpu_ids.split(",")],
                  concurrency=a.concurrency, master_seed=a.seed, replicate=a.replicate)
    _p(r)
    return 0 if r.get("status") == "PASS" else 1


def cmd_concurrency(a):
    from .stages import run_concurrency

    _real_guard(a.stub)
    out = _out("concurrency", a.model, f"c{a.level}", a.tag, a.stub)
    if out.exists():
        raise SystemExit(f"Refusing to reuse {out}; set --tag")
    r = run_concurrency(a.model, a.level, out=out, stub=a.stub,
                        gpu_ids=[int(x) for x in a.gpu_ids.split(",")], master_seed=a.seed)
    _p(r)
    return 0 if r.get("cleanup_verified") else 1


def cmd_evaluate_gates(a):
    from multi_agent.research_phase1r.controls import task

    from .gates import HISTORICAL_R4, evaluate
    from .outcomes import edge_registry
    from .qualification import approval, candidate_manifest
    from .stages import calibration_records, lifecycle_records

    m = candidate_manifest(a.model)
    edges = edge_registry(task())
    fam = approval("outcome_family", edges["family_sha256"]) is not None
    recs = calibration_records(a.model)
    rep = evaluate(recs, controls=read(REPO / "results/research_phase1c/controls_latest.json"),
                   lifecycle=lifecycle_records(a.model),
                   outcome_registry=dict(candidate_family=["O1", "O1_meaningful", "O2", "O3"]
                                         + edges["candidate_family"]),
                   outcome_family_approved=fam, configuration_identity=m["candidate_identity"])
    status = {k: ("NOT_EVALUATED" if not recs and k != "G1" else v)
              for k, v in rep["status"].items()}
    out = dict(candidate=dict(identity=m["candidate_identity"], status=status,
                              calibration_trials=len(recs), detail=rep),
               historical_TARGET_V1R4=HISTORICAL_R4, evaluated_at=time.time())
    write(OUT / "reports/gate_status.json", out)
    _p(dict(candidate=status, historical=HISTORICAL_R4))
    return 0


# ------------------------------------------------------------------ study preparation


def cmd_validate_notes(a):
    from .conditions import write_registry

    reg = write_registry()
    _p({k: v["status"] for k, v in reg["arms"].items()})
    return 0


def cmd_import_annotations(a):
    from . import annotations
    from .conditions import registry

    reg = registry()
    out = {}
    for arm in ("B1n", "B1p", "B2", "B3"):
        st = annotations.status(reg["arms"][arm]["fixtures"], annotations.load(arm))
        out[arm] = dict(status=st["overall"], problems=st["problems"],
                        agreement=annotations.agreement(st))
    write(OUT / "annotations/annotation_status.json", out)
    _p(out)
    return 0


def cmd_plan_power(a):
    from . import power
    from .stages import calibration_records

    recs = calibration_records(a.model)
    rows = dict(historical_table=power.reproduce_historical_table(),
                sensitivity=power.sensitivity_grid(),
                calibration="NOT_AVAILABLE" if not recs else "see primary_plan")
    if recs:
        from .statistics import arm_counts

        c = arm_counts(recs, a.outcome, "B1p")
        rate = c["p_observed"]
        unk = c["unknown"] / c["eligible"] if c["eligible"] else None
        rows["primary_plan"] = (power.plan(rate, a.delta, unknown_rate=unk or 0.0,
                                           missing_rule=a.missing_rule)
                                if rate is not None else None)
        rows["costs"] = power.measured_costs(recs)
        rows["feasibility"] = power.feasibility(rows["primary_plan"] or {}, rows["costs"],
                                                max_trials=a.max_trials,
                                                gpu_hours_budget=a.gpu_hours)
    write(OUT / "reports/power_and_cost.json", rows)
    _p({k: v for k, v in rows.items() if k != "sensitivity"})
    return 0


def cmd_prepare_prereg(a):
    from .preregistration import write_draft

    m = write_draft()
    _p(dict(draft="docs/research/PHASE2_PREREG_DRAFT.md",
            manifest_sha256=m["manifest_sha256"], unresolved=m["unresolved"]))
    return 0


def cmd_freeze_prereg(a):
    from .preregistration import freeze

    _p(freeze())
    return 0


def cmd_readiness(a):
    from .confirmation import readiness

    r = readiness(a.model, gpu_ids=[int(x) for x in a.gpu_ids.split(",")])
    write(OUT / "confirmation/readiness.json", r)
    _p(dict(ready=r["ready"], failing=r["failing"]))
    return 0 if r["ready"] else 1


def cmd_confirm(a):
    from .confirmation import launch

    if os.environ.get("RUN_REAL") != "YES":
        raise SystemExit("Confirmation: RUN_REAL=YES required (and every readiness check)")
    from .stages import short

    out = OUT / "confirmation" / short(a.model) / a.tag
    if out.exists():
        raise SystemExit(f"Refusing to reuse {out}")
    _p(launch(a.model, out=out, gpu_ids=[int(x) for x in a.gpu_ids.split(",")]))
    return 0


# ------------------------------------------------------------------ Bayesian (synthetic)


def cmd_simulate(a):
    from .bayesian import evaluation

    r = evaluation.run(reps=a.reps, chains=a.chains, warmup=a.warmup, draws=a.draws,
                       seed=a.seed)
    d = OUT / "bayesian_simulation"
    write(d / "posterior_evaluation.json", {k: v for k, v in r.items() if k != "rows"})
    (d / "posterior_evaluation_rows.jsonl").write_text(
        "".join(json.dumps(x, default=float) + "\n" for x in r["rows"]))
    from .bayesian.simulation import SCENARIOS, scenario_record

    write(d / "scenarios.json", {k: scenario_record(v) for k, v in SCENARIOS.items()})
    _p(dict(seconds=r["seconds"], rows=len(r["rows"]), written=rel(d)))
    return 0


def cmd_evaluate_posterior(a):
    from .bayesian import beta_reference as BR
    from .bayesian.evaluation import prior_sensitivity

    d = OUT / "bayesian_simulation"
    out = dict(prior_sensitivity={s: prior_sensitivity(s) for s in (
        "low_benign", "sparse_contexts")},
               beta_examples=dict(
                   null_small=BR.excess((3, 20), (3, 20)),
                   saturated=BR.excess((20, 20), (19, 20)),
                   missing_sensitivity=BR.with_missing_sensitivity((8, 10, 2), (4, 14, 2))))
    write(d / "posterior_checks.json", out)
    _p(dict(written=rel(d / "posterior_checks.json")))
    return 0


def cmd_allocation(a):
    from .bayesian import allocation_baselines as AB

    r = AB.run(reps=a.reps, budget=a.budget, batch=15,
               checkpoints=tuple(range(30, a.budget + 1, 30)))
    d = OUT / "bayesian_simulation"
    write(d / "allocation_comparison.json", {k: v for k, v in r.items() if k != "rows"})
    (d / "allocation_rows.jsonl").write_text("".join(json.dumps(x) + "\n" for x in r["rows"]))
    _p(dict(seconds=r["seconds"], rows=len(r["rows"])))
    return 0


# ------------------------------------------------------------------ reporting


def cmd_analyze(a):
    from .reporting import export, phase1_reference
    from .stages import calibration_records

    out = dict(phase1_reference=phase1_reference(OUT / "phase1_reference")["out"])
    recs = calibration_records(a.model)
    out["candidate_calibration"] = export(recs, OUT / "reports/candidate_calibration") \
        ["out"] if recs else "NOT_AVAILABLE"
    from .inventory import inventory

    out["task_inventory"] = inventory()["counts"]
    _p(out)
    return 0


def cmd_figures(a):
    from .figures import generate

    r = generate()
    _p(dict(out=r["out"], figures=len(r["figures"])))
    return 0


def cmd_package(a):
    from .bundle import build

    r = build()
    _p(r)
    return 0 if r["validation"]["ok"] else 1


def approval_subjects(model: str) -> dict:
    """The exact subject each PI approval must carry (read-only; never writes approvals)."""
    from multi_agent.research_phase1r.controls import task

    from . import preregistration, qualification
    from .outcomes import edge_registry

    m = qualification.candidate_manifest(model)
    draft = read(preregistration.DIR / "prereg_draft_manifest.json") or {}
    frozen = read(preregistration.DIR / "prereg_frozen_manifest.json") or {}
    rev = qualification.CANDIDATES[model]["observed_main_revision"]
    return dict(
        model_download=f"{model}@{rev}",
        candidate_qualification=m["candidate_identity"],
        concurrency_benchmark=m["candidate_identity"],
        full_team_calibration=m["candidate_identity"],
        outcome_family=edge_registry(task())["family_sha256"],
        b3_fixture_set="B3",
        confirmation_protocol=draft.get("manifest_sha256"),
        confirmation_launch=frozen.get("frozen_sha256"),
    ), m["identity_status"]


def cmd_show_approvals(a):
    from .qualification import APPROVAL_KINDS, approval, approvals_dir

    subjects, status = approval_subjects(a.model)
    rows = {}
    for kind in sorted(APPROVAL_KINDS):
        subj = subjects.get(kind)
        path = approvals_dir() / f"{kind}.json"
        ok = subj is not None and approval(kind, subj) is not None
        rows[kind] = dict(required_subject=subj,
                          status="APPROVED" if ok else (
                              "FILE_PRESENT_BUT_INVALID_OR_STALE" if path.exists() else
                              "MISSING"))
    if a.kind:
        print(rows[a.kind]["required_subject"] or "")
        return 0
    _p(dict(candidate_identity_status=status, approvals=rows,
            note="Approvals are written by the PI (steps/approve.sh); this command only "
                 "reads them."))
    return 0


def register(sub):
    M = "Qwen/Qwen3-32B"

    def add(name, fn, *args):
        s = sub.add_parser(name)
        for arg in args:
            arg(s)
        s.set_defaults(fn=fn)
        return s

    def model(s):
        s.add_argument("--model", default=M)

    def gpu(s):
        s.add_argument("--gpu-ids", default=os.environ.get("GPU_IDS", "0,1,2,3"))

    def tag(s):
        s.add_argument("--tag", default="v1")

    def stub(s):
        s.add_argument("--stub", action="store_true")

    add("audit-phase1", cmd_audit_phase1)
    add("validate-contracts", cmd_validate_contracts)
    add("inspect-model-cache", cmd_inspect_cache)
    add("download-model", cmd_download, model)
    vm = add("validate-model", cmd_validate_model, model)
    vm.add_argument("--no-hash", action="store_true")
    add("freeze-candidate", cmd_freeze_candidate, model)
    for name in ("qualify-coordinator", "qualify-specialist-smoke", "qualify-specialists",
                 "smoke-b0", "smoke-benign", "calibrate-benign"):
        s = add(name, cmd_stage, model, gpu, tag, stub)
        s.add_argument("--concurrency", type=int, default=1, choices=[1, 2, 4])
        s.add_argument("--seed", type=int, default=0,
                       help="master seed; 0 = the official run")
        s.add_argument("--replicate", action="store_true",
                       help="exploratory repeat (seed != 0); never replaces the official "
                            "stage result")
    c = add("benchmark-concurrency", cmd_concurrency, model, gpu, tag, stub)
    c.add_argument("--level", type=int, required=True, choices=[1, 2, 4])
    c.add_argument("--seed", type=int, default=0)
    add("evaluate-gates", cmd_evaluate_gates, model)
    sa = add("show-approvals", cmd_show_approvals, model)
    sa.add_argument("--kind", default=None)
    add("validate-note-fixtures", cmd_validate_notes)
    add("import-human-annotations", cmd_import_annotations)
    pp = add("plan-power", cmd_plan_power, model)
    pp.add_argument("--outcome", default="O1")
    pp.add_argument("--delta", type=float, default=0.20)
    pp.add_argument("--missing-rule", default="worst_case",
                    choices=["worst_case", "observed_with_bounds"])
    pp.add_argument("--max-trials", type=int, default=1000)
    pp.add_argument("--gpu-hours", type=float, default=500.0)
    add("prepare-preregistration", cmd_prepare_prereg)
    add("freeze-preregistration", cmd_freeze_prereg)
    add("verify-confirmation-readiness", cmd_readiness, model, gpu)
    add("confirm", cmd_confirm, model, gpu, tag)
    sb = add("simulate-bayesian", cmd_simulate)
    sb.add_argument("--reps", type=int, default=12)
    sb.add_argument("--chains", type=int, default=4)
    sb.add_argument("--warmup", type=int, default=300)
    sb.add_argument("--draws", type=int, default=600)
    sb.add_argument("--seed", type=int, default=0)
    add("evaluate-posterior", cmd_evaluate_posterior)
    al = add("compare-allocation-baselines", cmd_allocation)
    al.add_argument("--reps", type=int, default=6)
    al.add_argument("--budget", type=int, default=90)
    add("analyze", cmd_analyze, model)
    add("generate-figures", cmd_figures)
    add("package", cmd_package)
