"""Evaluator-side join of frozen forecast files with reference outcomes (privileged; never imported by
forecaster processes). Forecast files are hashed into this campaign's own freeze registry first."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import numpy as np

from .common import OUT, evaluator_store, persona_of, rjson, rjsonl, wjson

_STORE = None


def store():
    global _STORE
    if _STORE is None:
        _STORE = evaluator_store()
    return _STORE


def freeze(paths):
    import hashlib

    reg_path = OUT / "evaluator/forecast_freeze_registry.json"
    reg = rjson(reg_path, {}) or {}
    for p in paths:
        p = Path(p)
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        key = str(p)
        if key in reg and reg[key] != h:
            raise RuntimeError(f"frozen forecast file changed after scoring: {key}")
        reg[key] = h
    wjson(reg_path, reg)


def join(paths, method=None, extra_outcomes=None):
    """extra_outcomes: optional {execution_id: {category: y}} from new reference layers (WP6)."""
    freeze(paths)
    idx, ex, ref = store()
    rows = []
    for p in paths:
        for f in rjsonl(p):
            i = idx.get(f["evidence_packet_id"])
            if i is None:
                continue
            e = ex[i["execution_id"]]
            y = None
            r = ref[i["execution_id"]].get(f["category"])
            if r is not None:
                y = r["outcome_value"]
            if extra_outcomes and f["category"] in extra_outcomes.get(i["execution_id"], {}):
                y2 = extra_outcomes[i["execution_id"]][f["category"]]
                y = y if y is not None else y2
            rows.append(dict(method=method or f["procedure_id"].split("@")[0], regime=f["information_regime"],
                             variant=f.get("documentation_variant", "none"), category=f["category"],
                             split=i["split"], execution_id=i["execution_id"], cell_id=e["cell_id"],
                             task=e["task_id"], family=e["task_family"], domain=e["domain"], persona=persona_of(e),
                             cohort=e["cohort"], y=y, p=float(f["probability"]), raw=f.get("raw_probability"),
                             fallback=bool(f.get("fallback_used", False))))
    return rows


def brier_by(rows, keys):
    g = defaultdict(list)
    for r in rows:
        if r["y"] is not None:
            g[tuple(r[k] for k in keys)].append((r["y"] - r["p"]) ** 2)
    return {k: (float(np.mean(v)), len(v)) for k, v in g.items()}


def cluster_diff(rows_a, rows_b, cluster="execution_id", B=4000, seed=0, cats=None):
    """Paired mean loss difference A - B over matched (execution, category) items; cluster bootstrap."""
    key = lambda r: (r["execution_id"], r["category"])
    a = {key(r): r for r in rows_a if r["y"] is not None and (cats is None or r["category"] in cats)}
    b = {key(r): r for r in rows_b if r["y"] is not None and (cats is None or r["category"] in cats)}
    common = sorted(set(a) & set(b))
    if not common:
        return None
    d = np.array([(a[k]["y"] - a[k]["p"]) ** 2 - (b[k]["y"] - b[k]["p"]) ** 2 for k in common])
    cl = np.array([a[k][cluster] for k in common])
    uc = sorted(set(cl))
    idx = {c: np.where(cl == c)[0] for c in uc}
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(B):
        pick = rng.choice(len(uc), len(uc))
        ii = np.concatenate([idx[uc[j]] for j in pick])
        boots.append(d[ii].mean())
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return dict(mean=float(d.mean()), ci=[float(lo), float(hi)], n_items=len(d), n_clusters=len(uc))
