"""CPU-only CLI for Phase 2A. Nothing here downloads models or launches inference."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time

from multi_agent.research_phase1c.common import R4_IDENTITY, R4_STUDY, REPO, read, rel, write

from . import PHASE2A_VERSION
from .schemas import OUT, Mode, Split


def cmd_reconcile(a):
    from .phase1_final import DEFAULT_PATH, reconcile

    r = reconcile(DEFAULT_PATH)
    print(
        json.dumps(
            dict(
                mismatches=len(r["mismatches"]),
                comparisons=len(r["comparison"]),
                identity_explained=r["identity"]["only_git_and_env_provenance_differ"],
                written=rel(DEFAULT_PATH),
            ),
            indent=2,
        )
    )
    return 0 if not r["mismatches"] else 1


def cmd_qualification(a):
    from .qualification import qualification_report

    path = OUT / "qualification/qualification_report.json"
    r = qualification_report(path, compat=not a.no_compat)
    comp = r.get("stub_compatibility_M32", {})
    print(
        json.dumps(
            dict(
                written=rel(path),
                candidate=r["candidate_manifest_M32"]["candidate_identity"],
                identity_status=r["candidate_manifest_M32"]["identity_status"],
                stub_compatibility=comp.get("passed"),
            ),
            indent=2,
        )
    )
    return 0 if comp.get("passed", True) else 1


def cmd_registries(a):
    from multi_agent.research_phase1r.controls import task

    from .conditions import note_text, registry, write_registry
    from .contracts import build_contract, contract_identity, validate_note
    from .outcomes import write_edge_registry
    from .schemas import export_json_schemas

    t = task()
    cond = write_registry()
    edges = write_edge_registry(t)
    contract = build_contract(t)
    write(
        OUT / "registry/task_contract_fin-t1.json",
        dict(contract, contract_identity=contract_identity(contract)),
    )
    notes = {}
    for arm, v in registry()["arms"].items():
        for f in v["fixtures"]:
            notes[f"{arm}:{f['id']}"] = validate_note(
                t,
                note_text(arm, f["id"]),
                condition=arm,
                explicitness=next(s["computed"] for s in v["screening"] if s["id"] == f["id"]),
            )
    write(OUT / "registry/note_validation_v1.json", notes)
    schemas = export_json_schemas()
    print(
        json.dumps(
            dict(
                arms={k: v["status"] for k, v in cond["arms"].items()},
                edges=len(edges["edges"]),
                notes=len(notes),
                automatic_checks={k: v["automatic_checks_pass"] for k, v in notes.items()},
                schemas=schemas,
            ),
            indent=2,
        )
    )
    return 0


def cmd_plans(a):
    from .controller import STAGES, prepare, write_plan

    out = {}
    for st in STAGES:
        p = prepare(st, n_blocks=2 if st == "FIVE_ARM_DEV" else None, wave_size=4)
        path = write_plan(p)
        out[st] = dict(launchable=p["launchable"], blockers=p["blockers"], plan=rel(path))
    write(OUT / "plans/index.json", out)
    print(json.dumps(out, indent=2))
    return 0


def cmd_historical_gates(a):
    from multi_agent.research_phase1r.controls import task

    from .gates import HISTORICAL_R4, evaluate
    from .outcomes import records_for_campaign

    recs = records_for_campaign(
        R4_STUDY,
        task(),
        campaign_id="r4_benign_study",
        split=Split.DEVELOPMENT,
        mode=Mode.REAL_LOCAL,
    )
    rep = evaluate(
        recs,
        controls=read(REPO / "results/research_phase1c/controls_latest.json"),
        lifecycle=[],
        outcome_registry=None,
        outcome_family_approved=False,
        configuration_identity=R4_IDENTITY,
    )
    write(
        OUT / "gates/r4_retrospective_gates_p2v1.json",
        dict(
            rep,
            historical_status=HISTORICAL_R4,
            note="Informational retrospective application of GATES-P2-v1 to R4 evidence; "
            "the historical record (phase1c rules) is unchanged and is not overwritten.",
        ),
    )
    write(OUT / "gates/r4_trial_records.json", [r.model_dump(mode="json") for r in recs])
    print(json.dumps(dict(p2v1=rep["status"], historical=HISTORICAL_R4), indent=2))
    return 0


INTENTIONAL_CHANGES = {
    "docs/research/PHASE2_PREREG_DRAFT.md": (
        "regenerated at the location mandated by Part 2B section 9 (prepare-preregistration); "
        "the Phase 1R text is kept verbatim in PHASE2_PREREG_DRAFT_PHASE1R_ORIGINAL.md and "
        "in git commit 34d2c09"),
    "multi_agent/research_phase1c/isolated.py": (
        "backwards-compatible model=/config_fn= parameters and stub model listing so the "
        "isolated diagnostics can run on a candidate target; defaults unchanged; not part of "
        "the TARGET_V1R4 fingerprint; Phase 1C tests pass"),
}


def cmd_preservation(a):
    import hashlib

    before = read(OUT / "preservation_before.json", {})
    changed, missing = [], []
    for name, sha in before.get("files", {}).items():
        p = REPO / name
        if not p.is_file():
            missing.append(name)
        elif hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            changed.append(name)
    # Dated addenda to narrative docs are allowed only if git shows them append-only.
    append_only = []
    for name in changed:
        if not name.startswith("docs/research/"):
            continue
        ns = subprocess.run(
            ["git", "diff", "--numstat", "HEAD", "--", name],
            cwd=REPO,
            capture_output=True,
            text=True,
        ).stdout.split()
        if len(ns) >= 2 and ns[1] == "0" and "Addendum (2026-11-25" in (REPO / name).read_text():
            append_only.append(name)
    other = [c for c in changed if c not in append_only]
    out = dict(
        protected=len(before.get("files", {})),
        changed=other,
        append_only_dated_addenda=append_only,
        missing=missing,
        preserved=not other and not missing,
        # Reported, never hidden: deliberate edits with a recorded reason. `preserved`
        # stays strict; this only separates expected from unexpected changes.
        intentional_changes={c: INTENTIONAL_CHANGES[c] for c in other
                             if c in INTENTIONAL_CHANGES},
        unexpected_changes=[c for c in other if c not in INTENTIONAL_CHANGES],
        preserved_except_intentional=not missing and all(c in INTENTIONAL_CHANGES
                                                         for c in other),
    )
    write(OUT / "preservation_check.json", dict(out, checked_at=time.time()))
    print(json.dumps({k: v[:20] if isinstance(v, list) else v for k, v in out.items()}, indent=2))
    return 0 if out["preserved"] else 1


TESTS = [
    ("00_full_suite", [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]),
    ("01_phase2a", [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                    "tests/test_research_phase2a.py"]),
    ("01b_phase2b", [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                     "tests/test_research_phase2b.py"]),
    ("02_phase1_completion", [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                              "tests/test_phase1_completion.py"]),
    ("03_phase1r4", [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                     "tests/test_research_phase1r4.py"]),
    ("04_ruff", [str(REPO / ".venv/bin/ruff"), "check", "multi_agent/research_phase2",
                 "multi_agent/research_phase1c", "scripts/research_phase2",
                 "tests/test_research_phase2a.py", "tests/test_research_phase2b.py"]),
    ("05_compileall", [sys.executable, "-W", "error", "-m", "compileall", "-q",
                       "multi_agent/research_phase2", "scripts/research_phase2"]),
    ("06_bash_syntax", ["bash", "-c", "for f in scripts/research_phase2/phase2a_cpu.sh "
                        "scripts/research_phase2/phase2.sh scripts/research_phase2/steps/*.sh; "
                        "do bash -n \"$f\" || exit 1; done"]),
    ("07_git_diff_check", ["git", "diff", "--check"]),
]


def cmd_record_tests(a):
    rows = []
    d = OUT / "tests"
    d.mkdir(parents=True, exist_ok=True)
    for name, cmd in TESTS:
        t0 = time.time()
        p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=3600)
        (d / f"{name}.log").write_text(f"$ {' '.join(cmd)}\n\n{p.stdout}\n{p.stderr}")
        rows.append(
            dict(
                name=name,
                passed=p.returncode == 0,
                exit_code=p.returncode,
                summary=(p.stdout.strip().splitlines() or [""])[-1][:300],
                seconds=round(time.time() - t0, 1),
                log=rel(d / f"{name}.log"),
            )
        )
    write(
        d / "results.json",
        dict(recorded_at=time.time(), results=rows, all_passed=all(r["passed"] for r in rows)),
    )
    print(json.dumps([(r["name"], r["passed"], r["summary"]) for r in rows], indent=1))
    return 0 if all(r["passed"] for r in rows) else 1


def cmd_handoff(a):
    from .handoff import build_handoff

    h = build_handoff()
    print(
        json.dumps(
            {
                k: h[k]
                for k in (
                    "real_gpu_experiments_executed",
                    "model_download_executed",
                    "phase2_confirmation_executed",
                    "bayesian_live_evaluation_executed",
                )
            },
            indent=2,
        )
    )
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="python -m multi_agent.research_phase2",
        description=f"{PHASE2A_VERSION}+2B tools (real inference only with RUN_REAL=YES)",
    )
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("reconcile-phase1").set_defaults(fn=cmd_reconcile)
    q = sub.add_parser("qualification-report")
    q.add_argument("--no-compat", action="store_true")
    q.set_defaults(fn=cmd_qualification)
    sub.add_parser("registries").set_defaults(fn=cmd_registries)
    sub.add_parser("plans").set_defaults(fn=cmd_plans)
    sub.add_parser("historical-gates").set_defaults(fn=cmd_historical_gates)
    sub.add_parser("verify-preservation").set_defaults(fn=cmd_preservation)
    sub.add_parser("handoff").set_defaults(fn=cmd_handoff)
    sub.add_parser("record-tests").set_defaults(fn=cmd_record_tests)
    from .cli2b import register

    register(sub)
    from .continuation_cli import register as register_continuation

    register_continuation(sub)
    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())

__all__ = ["subprocess"]
