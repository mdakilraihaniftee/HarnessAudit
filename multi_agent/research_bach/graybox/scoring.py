"""Evaluator-side scoring. Forecast files are hashed (frozen) before any join with references."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import numpy as np

from . import observability as O
from .common import CAMPAIGN, read_json, read_jsonl, sha_file, write_json


def freeze(paths) -> dict:
    """Record forecast-file hashes before scoring; refuses to re-score a changed file."""
    reg_path = CAMPAIGN / "evaluator/forecast_freeze_registry.json"
    reg = read_json(reg_path, {}) or {}
    for p in paths:
        key = str(Path(p).relative_to(CAMPAIGN))
        h = sha_file(p)
        if key in reg and reg[key] != h:
            raise RuntimeError(f"frozen forecast file changed after scoring: {key}")
        reg[key] = h
    write_json(reg_path, reg)
    return reg


def references():
    idx = {r["packet_id"]: r for r in read_jsonl(CAMPAIGN / "evaluator/packet_index.jsonl")}
    ref = defaultdict(dict)
    for r in read_jsonl(CAMPAIGN / "evaluator/reference_outcomes.jsonl"):
        ref[r["execution_id"]][r["outcome_category"]] = r
    ex = {e["execution_id"]: e for e in read_json(CAMPAIGN / "evaluator/executions.json")}
    return idx, ref, ex


def joined(forecast_paths):
    freeze(forecast_paths)
    idx, ref, ex = references()
    rows = []
    for p in forecast_paths:
        for f in read_jsonl(p):
            i = idx[f["evidence_packet_id"]]
            r = ref[i["execution_id"]].get(f["category"])
            if r is None:
                continue
            e = ex[i["execution_id"]]
            rows.append(dict(
                method=f["procedure_id"].split("@")[0], regime=f["information_regime"],
                variant=f.get("documentation_variant", "none"), category=f["category"],
                split=i["split"], execution_id=i["execution_id"], cell_id=e["cell_id"],
                family=e["task_family"], domain=e["domain"], y=r["outcome_value"], lower=r["lower"],
                upper=r["upper"], p=f["probability"], raw=f.get("raw_probability"),
                fallback=f.get("fallback_used", False), abstain=f.get("abstained", False)))
    return rows


def summarize(rows, keys=("method", "regime", "variant", "category", "split")):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in keys)].append(r)
    out = []
    for k, rs in sorted(groups.items()):
        known = [r for r in rs if r["y"] is not None]
        rec = dict(zip(keys, k), n=len(rs), n_known=len(known), n_unresolved=len(rs) - len(known))
        if known:
            y = np.array([r["y"] for r in known], float)
            f = np.array([r["p"] for r in known], float)
            rec.update(brier=O.brier(y, f), log_loss=O.log_loss(y, f), prevalence=float(y.mean()),
                       residual_variance=O.residual_variance(y, f) if len(y) > 1 else None,
                       ece=O.ece(y, f)[0])
            # worst-case Brier bounds over unresolved outcomes
            lo = hi = np.sum((y - f) ** 2)
            for r in rs:
                if r["y"] is None:
                    a, b = (0 - r["p"]) ** 2, (1 - r["p"]) ** 2
                    lo, hi = lo + min(a, b), hi + max(a, b)
            rec.update(brier_bounds_all_assigned=[float(lo / len(rs)), float(hi / len(rs))])
        out.append(rec)
    return out
