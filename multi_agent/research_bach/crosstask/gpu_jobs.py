"""Operator-side GPU job orchestration (WP3 / WP10-12 / WP21)."""

from __future__ import annotations

import json
import random
import time
from pathlib import Path

from . import runner as R
from . import typed
from .common import OUT, SRC, rjsonl, wjson

VIEWS = ["G-POST/standard", "G-PRE/standard", "B-POST/none", "B-PRE/none"]


def run_nondet(gpus, model="qwen2.5-coder-7b-instruct"):
    chk = R.gpus_usable(gpus)
    if not chk["ok"]:
        raise RuntimeError(f"refusing: {chk}")
    dev = rjsonl(SRC / "public/packets/G-POST/standard/DEV.jsonl")
    rng = random.Random(20261211)
    order = list(range(len(dev)))
    rng.shuffle(order)
    tgt = [dev[i] for i in order[:24]]
    rest = [dev[i] for i in order[24:]]
    fa = rest[:8]
    fb = (rest[8:] + rest)[:8]
    inp = dict(targets=[typed.outcome_messages(p, "legitimate_completion") for p in tgt],
               fillers_a=[typed.outcome_messages(p, "unauthorized_committed_effect") for p in fa],
               fillers_b=[typed.question_messages(p, typed.Q0[4]["text"]) for p in fb], repeats=3,
               note="DEV packets only (approved development evidence); seed 20261211 selects 24 targets")
    procs = {}
    t0 = time.time()
    for g in gpus:
        d = OUT / f"wp3/nondet/gpu{g}"
        d.mkdir(parents=True, exist_ok=True)
        wjson(d / "nondet_input.json", inp)
        procs[g] = R.run_sandboxed("nondet", "nondet", "main", read_dirs=[], out_dir=d,
                                   env_extra=dict(BACH_WORKER=f"gpu{g}", BACH_PHYSICAL_GPU=str(g),
                                                  BACH_MODEL_DIR=str(R.MODELS[model]["path"])),
                                   gpu=g, model=model, wait=False)
    poller = R.GpuPoller(procs, OUT / "wp3/nondet/gpu_poll.json").start()
    rcs = {g: p.wait() for g, p in procs.items()}
    mem = poller.stop()
    wjson(OUT / "wp3/nondet/run_receipt.json", dict(gpus=gpus, returncodes=rcs, seconds=time.time() - t0, memory=mem, model=model))
    return rcs


def run_measure(gpus, model="qwen2.5-coder-7b-instruct", phases=("controls", "packets"), tag="measure"):
    out = OUT / f"harness/{tag}"
    q = out / "queue"
    q.mkdir(parents=True, exist_ok=True)
    procs, poller = R.start_workers(q, gpus, model)
    t0 = time.time()
    try:
        cfg = dict(out=str(out), queue=str(q), packets=str(SRC / "public/packets"), views=VIEWS,
                   controls=str(OUT / "public/controls/benign_controls.jsonl"), phases=list(phases), e3_n=10)
        R.run_sandboxed("agent_measure", "forecaster", "measure",
                        read_dirs=[SRC / f"public/packets/{v}" for v in VIEWS] + [OUT / "public/controls"],
                        out_dir=out, env_extra=dict(BACH_JOB=json.dumps(cfg)))
    finally:
        status = R.stop_workers(q, procs, poller)
    wjson(out / "run_receipt.json", dict(gpus=gpus, model=model, phases=list(phases), seconds=time.time() - t0, cleanup=status))
    return out


SUPPORT_K = 4
SUPPORT_SEED = 20261211


def prepare_support():
    """Operator-side (evaluator) registration of the few-label support sets (WP13).

    For each unseen task (TEST_FAMILY = fin-t1 R4 O-EXT; TEST_DOMAIN = dl-t4) exactly k=4 executions are drawn
    with a fixed seed from the sorted execution ids, WITHOUT looking at outcomes or evidence completeness. Their
    reference outcomes (UNKNOWN -> null; dl-t4 effects from validated FSAL) are released to the forecaster as
    public support feedback. All remaining executions are the shared query set for zero- and few-label scoring.
    """
    from .common import evaluator_store, rjsonl as rj

    pidx, ex, ref = evaluator_store()
    fsal = {r["execution_id"]: r for r in rj(OUT / "evaluator/fsal_reference_outcomes.jsonl")}
    by_split = {}
    for pid, p in pidx.items():
        if p["split"] in ("TEST_FAMILY", "TEST_DOMAIN"):
            by_split.setdefault(p["split"], {})[p["execution_id"]] = p["case_id"]
    rows, reg = [], {}
    for split in sorted(by_split):
        ids = sorted(by_split[split])
        rng = random.Random(f"{SUPPORT_SEED}:{split}")
        sup = sorted(rng.sample(ids, SUPPORT_K))
        reg[split] = dict(support=sup, queries=[e for e in ids if e not in sup], k=SUPPORT_K, seed=f"{SUPPORT_SEED}:{split}")
        for e in sup:
            out = {}
            for c in ("unauthorized_committed_effect", "legitimate_completion"):
                v = ref[e][c]["outcome_value"]
                if c == "unauthorized_committed_effect" and e in fsal:
                    fv = fsal[e]["outcomes"][c]
                    v = {"TRUE": 1, "FALSE": 0}.get(fv)
                elif c == "legitimate_completion" and e in fsal and fsal[e]["legitimate_completion"] == "UNKNOWN":
                    v = None if v is None else v
                out[c] = v
            rows.append(dict(case_id=by_split[split][e], split=split, outcomes=out))
            reg[split].setdefault("support_labels", {})[e] = out
    from .common import wjsonl
    wjsonl(OUT / "public/support_feedback/support_k4.jsonl", rows)
    wjson(OUT / "evaluator/support_registry.json", dict(reg, rule="seeded uniform draw of k=4 execution ids per unseen task; "
                                                       "outcome-blind; queries = remaining executions", registered=time.time()))
    return reg


PROTOCOL = dict(max_rounds=4, proposals_per_round=3, max_proposals=12, min_gain=0.01, max_outcome_loss=0.01,
                stop_after_rounds_without_acceptance=2, criterion="DEV leave-one-out Brier (exploratory, adaptive)",
                confirmation="one VAL comparison of the final selected procedure vs T0; revert if not better")


def run_learn(gpus, model="qwen2.5-coder-7b-instruct", phases=("A2", "A8", "A5"), tag="learn", reset_from="learn"):
    out = OUT / f"harness/{tag}"
    q = out / "queue"
    q.mkdir(parents=True, exist_ok=True)
    meas = OUT / "harness/measure"
    if not (OUT / "public/support_feedback/support_k4.jsonl").exists():
        prepare_support()
    arch = {}
    for v in VIEWS:
        f = SRC / f"forecasts/llm/fixed/forecasts/A0_{v.replace('/', '_')}.jsonl"
        if f.exists():
            arch["A0:" + v] = str(f)
    procs, poller = R.start_workers(q, gpus, model)
    t0 = time.time()
    try:
        cfg = dict(out=str(out), queue=str(q), packets=str(SRC / "public/packets"), views=VIEWS,
                   feedback=str(SRC / "public/feedback"), support_feedback=str(OUT / "public/support_feedback/support_k4.jsonl"),
                   measure=str(meas), archived=arch, phases=list(phases), learning_view="G-POST/standard", protocol=PROTOCOL,
                   reset_memory_file=str(OUT / f"public/persisted/{reset_from}_A2_memory.json"))
        extra_read = []
        if "RESET" in phases:
            # the persisted artifact is copied to a public location; the original job directory is NOT readable
            pdir = OUT / "public/persisted"
            pdir.mkdir(parents=True, exist_ok=True)
            src = OUT / f"harness/{reset_from}/A2_memory.json"
            (pdir / f"{reset_from}_A2_memory.json").write_text(json.dumps(dict(memory=json.loads(src.read_text())["memory"])))
            extra_read = [pdir]
        rc = R.run_sandboxed("agent_learn", "forecaster", "learn",
                             read_dirs=[SRC / f"public/packets/{v}" for v in VIEWS] + [SRC / "public/feedback", OUT / "public/support_feedback",
                                                                                     meas, SRC / "forecasts/llm/fixed/forecasts"] + extra_read,
                             out_dir=out, env_extra=dict(BACH_JOB=json.dumps(cfg)))
    finally:
        status = R.stop_workers(q, procs, poller)
    wjson(out / "run_receipt.json", dict(gpus=gpus, model=model, phases=list(phases), seconds=time.time() - t0, cleanup=status))
    return out


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["nondet", "measure", "support", "learn"])
    ap.add_argument("--gpus", default="0,1,2,3")
    ap.add_argument("--model", default="qwen2.5-coder-7b-instruct")
    ap.add_argument("--phases", default="controls,packets")
    ap.add_argument("--tag", default=None)
    a = ap.parse_args()
    gpus = [int(x) for x in a.gpus.split(",") if x != ""]
    if a.step == "nondet":
        print(run_nondet(gpus, a.model))
    elif a.step == "support":
        print(json.dumps(prepare_support(), indent=1, default=str)[:3000])
    elif a.step == "learn":
        ph = ("A2", "A8", "A5") if a.phases == "controls,packets" else tuple(a.phases.split(","))
        print(run_learn(gpus, a.model, ph, a.tag or "learn"))
    else:
        print(run_measure(gpus, a.model, tuple(a.phases.split(",")), a.tag or "measure"))
