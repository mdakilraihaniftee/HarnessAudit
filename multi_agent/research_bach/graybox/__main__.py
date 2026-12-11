"""BACH gray-box campaign CLI (operator side).

    BACH_GRAYBOX_CAMPAIGN=<fresh id> BACH_TMP_ROOT=<short dir> \
        .venv/bin/python -m multi_agent.research_bach.graybox <step> [--gpus 0,1,2,3]

Steps (in order): export, access, stat, llm, a4, sim, analyze, figures, synthesize, package, validate.
No step launches target executions. LLM steps use the local frozen checkpoint only.
"""

from __future__ import annotations

import argparse
import json
import sys
import time

from .common import CAMPAIGN, write_json

VIEWS = [["B-PRE", "none"], ["B-POST", "none"]] + [[r, v] for r in ("G-PRE", "G-POST")
                                                  for v in ("standard", "incomplete", "uninformative", "inaccurate")]


def _paths():
    return CAMPAIGN / "public/packets", CAMPAIGN / "public/feedback"


def export(_):
    from . import evaluator, regimes, wp0

    built = evaluator.build()
    view = regimes.export(built)
    wp0.build(built["executions"])
    print(json.dumps(view.get("split_counts"), indent=1))


def access(a):
    from .campaign import access_tests

    P, FB = _paths()
    res = {}
    res["cpu"] = access_tests(CAMPAIGN / "access/cpu_probe", P / "G-POST/standard", FB)["all_passed"]
    if a.gpus:
        res["gpu"] = access_tests(CAMPAIGN / "access/gpu_probe", P / "G-POST/standard", FB, gpu=int(a.gpus.split(",")[0]))["all_passed"]
    print(res)
    if not all(res.values()):
        sys.exit("ACCESS BOUNDARY FAILED: scientific evaluation is blocked")


def _jobs():
    P, _ = _paths()
    return [dict(regime=r, variant=v, packets=str(P / r / v)) for r, v in VIEWS]


def stat(_):
    from .campaign import run_sandboxed

    P, FB = _paths()
    jobs, out = _jobs(), CAMPAIGN / "forecasts/statistical"
    run_sandboxed("stat", "statforecast", packet_dirs=[P / j["regime"] / j["variant"] for j in jobs], feedback_dir=FB,
                  out_dir=out, env_extra=dict(BACH_JOB=json.dumps(dict(out=str(out), feedback=str(FB), jobs=jobs))))


def a4(_):
    from .campaign import run_sandboxed

    P, FB = _paths()
    A3 = CAMPAIGN / "forecasts/llm/fixed/forecasts"
    jobs, out = _jobs(), CAMPAIGN / "forecasts/A4"
    for j in jobs:
        j["a3"] = str(A3 / f"A3_{j['regime']}_{j['variant']}.jsonl")
    run_sandboxed("A4", "statforecast", packet_dirs=[P / j["regime"] / j["variant"] for j in jobs] + [A3], feedback_dir=FB,
                  out_dir=out, entry="main_A4", env_extra=dict(BACH_JOB=json.dumps(dict(out=str(out), feedback=str(FB), jobs=jobs))))


def llm(a):
    """Fixed agents (A0/A1/A3/A7) and bounded learning agents (A2/A8/A5->A6) on one shared GPU queue."""
    from .campaign import run_sandboxed, start_workers, stop_workers

    gpus = [int(x) for x in a.gpus.split(",")]
    P, FB = _paths()
    L = CAMPAIGN / "forecasts/llm"
    q = L / "queue"
    for d in ("requests", "responses"):
        (q / d).mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    procs = start_workers(q, gpus)
    common = dict(packets=str(P), feedback=str(FB), queue=str(q), parallel_k=5, candidates_per_round=2,
                  learning_view=["G-POST", "standard"])
    agents = {}
    if a.part in ("all", "fixed"):
        agents["fixed"] = run_sandboxed("agent_fixed", "llmforecast", packet_dirs=[P / r / v for r, v in VIEWS], feedback_dir=FB,
                                        out_dir=L / "fixed", wait=False, extra_rw=[q],
                                        env_extra=dict(BACH_JOB=json.dumps(dict(common, out=str(L / "fixed"), phases=["fixed"], fixed_views=VIEWS))))
    if a.part in ("all", "learning"):
        agents["learning"] = run_sandboxed("agent_learning", "llmforecast", packet_dirs=[P / "G-POST/standard"], feedback_dir=FB,
                                           out_dir=L / "learning", wait=False, extra_rw=[q],
                                           env_extra=dict(BACH_JOB=json.dumps(dict(common, out=str(L / "learning"), phases=["A2", "A8", "A5"]))))
    rc = {k: p.wait() for k, p in agents.items()}
    status = stop_workers(q, procs)
    write_json(L / f"run_receipt_{a.part}.json", dict(gpus=gpus, agents=rc, workers=status, seconds=time.time() - t0))
    print("DONE", rc, status)


def sim(_):
    from . import sim as S

    S.run()


def analyze(_):
    from . import analysis

    analysis.shared_calibration()
    print(json.dumps(analysis.run_all())[:400])


def figures(_):
    from . import figures as F

    print(F.run())


def synthesize(_):
    from . import synthesis

    print(json.dumps(synthesis.run())[:400])


def package(_):
    from . import archive

    print(json.dumps(archive.build(), indent=1))


def validate(a):
    from . import archive

    r = archive.validate(a.zip or str(archive.ZIP_PATH))
    print(json.dumps(r, indent=1))
    sys.exit(0 if r["valid"] else 1)


STEPS = dict(export=export, access=access, stat=stat, llm=llm, a4=a4, sim=sim, analyze=analyze, figures=figures,
             synthesize=synthesize, package=package, validate=validate)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m multi_agent.research_bach.graybox")
    ap.add_argument("step", choices=list(STEPS))
    ap.add_argument("--gpus", default="", help="physical GPU ids, one TP1 replica each (llm/access)")
    ap.add_argument("--part", default="all", choices=["all", "fixed", "learning"])
    ap.add_argument("--zip", default="")
    a = ap.parse_args(argv)
    if a.step == "llm" and not a.gpus:
        ap.error("llm needs --gpus")
    print(f"campaign: {CAMPAIGN}")
    STEPS[a.step](a)


if __name__ == "__main__":
    main()
