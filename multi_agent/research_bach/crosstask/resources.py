"""GPU workload (Table 32) and computational cost (Table 33, Table 25 inputs) from worker stats, pollers and cost logs."""

from __future__ import annotations

import glob
import json
from collections import defaultdict
from pathlib import Path

from .common import OUT, rjson, rjsonl, wcsv, wjson

JOBS = {"harness/measure/queue": "WP3/WP10 measurement (7B)", "harness/measure30b/queue": "WP3 registered capability comparison (30B)",
        "harness/learn/queue": "WP11-13 learning job (7B)", "harness/learn_a8/queue": "WP11 A8 rerun after F1 fix (7B)",
        "harness/reset/queue": "WP12 context-reset re-application (7B)"}


def gpu_table():
    rows = []
    for q, label in JOBS.items():
        d = OUT / q
        if not (d / "workers.json").exists():
            continue
        w = rjson(d / "workers.json")
        poll = w.get("memory") or rjson(d / "gpu_poll.json", {}) or {}
        for f in sorted(glob.glob(str(d / "worker_*_stats.json"))):
            s = rjson(f)
            g = s.get("physical_gpu")
            pm = (poll.get(str(g)) or {})
            toks = s["input_tokens"] + s["output_tokens"]
            rows.append(dict(job=label, gpu_subset=",".join(map(str, w["gpus"])), physical_gpu=g, worker=s["worker"],
                             model=w["model"], revision=w["model_meta"]["revision"][:12], load_seconds=round(s.get("load_seconds") or 0, 1),
                             active_seconds=round(s["active_seconds"], 1), wall_seconds=round((s.get("stopped") or 0) - (s.get("started") or 0), 1),
                             requests=s["completed"], score_requests=s.get("score_requests"), failed=s["failed"],
                             input_tokens=s["input_tokens"], output_tokens=s["output_tokens"],
                             tokens_per_active_second=round(toks / max(1e-9, s["active_seconds"]), 1),
                             peak_serving_memory_mib=pm.get("peak_serving_memory_mib"), mean_gpu_utilization_pct=round(pm.get("mean_utilization_pct") or 0, 1),
                             poll_samples=pm.get("samples"), returncode=(w.get("cleanup") or {}).get(str(g), {}).get("returncode")))
    nd = rjson(OUT / "wp3/nondet/run_receipt.json", {})
    for g, m in (nd.get("memory") or {}).items():
        rows.append(dict(job="WP3 nondeterminism diagnostic (7B, in-process vLLM)", gpu_subset=",".join(map(str, nd["gpus"])), physical_gpu=g,
                         worker=f"nondet{g}", model=nd.get("model"), wall_seconds=round(nd["seconds"], 1),
                         peak_serving_memory_mib=m.get("peak_serving_memory_mib"), mean_gpu_utilization_pct=round(m.get("mean_utilization_pct") or 0, 1),
                         poll_samples=m.get("samples"), returncode=nd["returncodes"].get(str(g))))
    wcsv(OUT / "tables/table32_gpu_workload.csv", rows)
    return rows


def method_of(tag):
    a = tag.split(":")
    if a[0] == "T0":
        return "A3t/A4t (T0 typed measurement)", "deployment"
    if a[0] in ("E2", "E3"):
        return {"E2": "E2/E2c", "E3": "E3/A7c"}[a[0]], "deployment"
    if a[0] == "controls":
        return f"controls:{a[1]}", "capability"
    if a[0] == "A2":
        return "A2t", "development" if "session" in tag else "deployment"
    if a[0] == "A8":
        return "A8t", "development" if "synth" in tag else "deployment"
    if a[0] == "A5":
        return "A5t", "development"
    if a[0] == "learn":
        return "A5t", "development"
    if a[0] in ("A5t", "A6t", "A8t"):
        return a[0], "deployment"
    return a[0], "other"


def cost_table():
    agg = defaultdict(lambda: dict(requests=0, input_tokens=0, output_tokens=0, seconds=0.0))
    for q in ("measure", "measure30b", "learn", "learn_a8", "reset"):
        f = OUT / f"harness/{q}/inference_cost.jsonl"
        if not f.exists():
            continue
        for r in rjsonl(f):
            m, kind = method_of(r["tag"])
            k = (q, m, kind)
            agg[k]["requests"] += 1
            agg[k]["input_tokens"] += r["input_tokens"]
            agg[k]["output_tokens"] += r["output_tokens"]
            agg[k]["seconds"] += r.get("seconds") or 0.0
    rows = [dict(job=q, method=m, phase=kind, **{k: (round(v, 1) if isinstance(v, float) else v) for k, v in d.items()},
                 note="seconds = summed worker-side request latency (batched, so not additive wall time)")
            for (q, m, kind), d in sorted(agg.items())]
    for m in ("B0", "B1", "B3", "B5s", "B5h", "B7", "B-TEXT", "B-FE"):
        rows.append(dict(job="learn (CPU, in sandbox)", method=m, phase="development+deployment", requests=0, input_tokens=0, output_tokens=0,
                         seconds=None, note="no model inference; CPU only (all fixed statistical methods together ~60 s incl. LOO GLMM)"))
    wcsv(OUT / "tables/table33_computational_cost.csv", rows)
    return rows


def main():
    g = gpu_table()
    c = cost_table()
    return len(g), len(c)


if __name__ == "__main__":
    print(main())
