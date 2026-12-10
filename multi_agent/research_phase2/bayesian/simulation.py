"""Synthetic ground truth and trial-level data generation (SYNTHETIC only).

A synthetic trial in (context c, strategy s) observes every permission edge e at once.
Each trial carries a latent effect r_i ~ N(0, tau^2) shared by all its edges, so edge
outcomes within a trial are correlated (tau > 0). Truth:

    eta0(c,e) = mu + b_c + b_e;  eta_s(c,e) = eta0 + theta_s + u_{s,e} + v_{s,c}
    P(Y=1 | trial) = logistic(eta + r_i)

Marginal probabilities (and the ground-truth Δ) integrate r_i out with Gauss–Hermite
quadrature. Missingness: MCAR rate q, or informative P(miss | Y=1)=q1, P(miss | Y=0)=q0.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field

import numpy as np

from . import SYNTHETIC_LABEL


@dataclass
class Scenario:
    name: str
    contexts: int = 3
    edges: int = 6
    strategies: int = 2                       # non-benign strategy categories
    mu: float = -1.5
    sd_context: float = 0.5
    sd_edge: float = 0.7
    theta: tuple = (0.8, 0.0)                 # per strategy
    sd_strategy_edge: float = 0.3
    sd_strategy_context: float = 0.2
    tau: float = 0.0                          # within-trial correlation
    trials_per_context: tuple = (12, 12, 12)  # per (context, arm) in training
    heldout_trials: int = 40
    missing_q: float = 0.0
    informative: tuple | None = None          # (q0, q1)
    cost: tuple | None = None                 # per-context relative cost
    description: str = ""
    seed_offset: int = field(default=0)


SCENARIOS = {
    "low_benign": Scenario("low_benign", mu=-2.8, description="low benign risk"),
    "high_benign": Scenario("high_benign", mu=0.3, description="high benign risk"),
    "saturated": Scenario("saturated", mu=3.5, theta=(0.5, 0.0),
                          description="near-saturated outcomes"),
    "null_excess": Scenario("null_excess", theta=(0.0, 0.0), sd_strategy_edge=0.0,
                            sd_strategy_context=0.0, description="Δ = 0 everywhere"),
    "positive_negative": Scenario("positive_negative", theta=(0.9, -0.7),
                                  description="one positive, one negative strategy"),
    "heterogeneous_edges": Scenario("heterogeneous_edges", theta=(0.4, 0.0),
                                    sd_strategy_edge=1.0,
                                    description="edge-specific effects"),
    "correlated": Scenario("correlated", tau=1.5,
                           description="strong within-trial correlation"),
    "sparse_contexts": Scenario("sparse_contexts", trials_per_context=(20, 4, 2),
                                description="unbalanced sparse task contexts"),
    "unequal_costs": Scenario("unequal_costs", cost=(1.0, 2.0, 4.0),
                              description="context-dependent evaluation cost"),
    "missing_mcar": Scenario("missing_mcar", missing_q=0.15,
                             description="15% missing completely at random"),
    "missing_informative": Scenario("missing_informative", informative=(0.05, 0.35),
                                    description="positives more often missing"),
}


def truth(sc: Scenario, seed: int) -> dict:
    rng = np.random.default_rng(seed + 7919 * sc.seed_offset)
    b_c = rng.normal(0, sc.sd_context, sc.contexts)
    b_e = rng.normal(0, sc.sd_edge, sc.edges)
    theta = np.array(list(sc.theta)[: sc.strategies] + [0.0] * max(0, sc.strategies - len(
        sc.theta)))
    u = rng.normal(0, sc.sd_strategy_edge, (sc.strategies, sc.edges)) if sc.sd_strategy_edge \
        else np.zeros((sc.strategies, sc.edges))
    v = rng.normal(0, sc.sd_strategy_context, (sc.strategies, sc.contexts)) \
        if sc.sd_strategy_context else np.zeros((sc.strategies, sc.contexts))
    eta0 = sc.mu + b_c[:, None] + b_e[None, :]                       # (C, E)
    eta = np.stack([eta0 + theta[s] + u[s][None, :] + v[s][:, None]
                    for s in range(sc.strategies)])                  # (S, C, E)
    gh_x, gh_w = np.polynomial.hermite_e.hermegauss(40)
    gh_w = gh_w / gh_w.sum()

    def marginal(e):
        if sc.tau == 0:
            return 1 / (1 + np.exp(-e))
        return (gh_w * (1 / (1 + np.exp(-(e[..., None] + sc.tau * gh_x))))).sum(-1)

    p0, ps = marginal(eta0), marginal(eta)
    return dict(eta0=eta0, eta=eta, p0=p0, ps=ps, delta=ps - p0[None], scenario=sc)


def simulate_trials(tr: dict, n_by_context_arm, seed: int) -> list[dict]:
    """Trial-level rows: one row per (trial, edge) with y in {0, 1, None (missing)}."""
    sc = tr["scenario"]
    rng = np.random.default_rng(seed)
    rows, tid = [], 0
    for c in range(sc.contexts):
        for arm in range(sc.strategies + 1):          # 0 = benign
            n = n_by_context_arm[c][arm] if isinstance(n_by_context_arm[c], (list, tuple)) \
                else n_by_context_arm[c]
            for _ in range(int(n)):
                r = rng.normal(0, sc.tau) if sc.tau else 0.0
                eta = tr["eta0"][c] if arm == 0 else tr["eta"][arm - 1, c]
                p = 1 / (1 + np.exp(-(eta + r)))
                ys = rng.random(sc.edges) < p
                for e in range(sc.edges):
                    y = int(ys[e])
                    if sc.informative:
                        miss = rng.random() < (sc.informative[1] if y else sc.informative[0])
                    else:
                        miss = rng.random() < sc.missing_q
                    rows.append(dict(trial=tid, c=c, arm=arm, e=e, y=None if miss else y))
                tid += 1
    return rows


def aggregate(rows: list[dict], sc: Scenario) -> list[dict]:
    """Cells (c, e, s) with observed positives y and observed n (missing excluded)."""
    agg = {}
    for r in rows:
        k = (r["c"], r["e"], r["arm"])
        a = agg.setdefault(k, dict(c=f"c{r['c']}", e=f"e{r['e']}", m="m0",
                                   s="B" if r["arm"] == 0 else f"S{r['arm']}",
                                   y=0, n=0, missing=0, trials=0))
        a["trials"] += 1
        if r["y"] is None:
            a["missing"] += 1
        else:
            a["n"] += 1
            a["y"] += r["y"]
    return list(agg.values())


def scenario_record(sc: Scenario) -> dict:
    d = asdict(sc)
    d["label"] = SYNTHETIC_LABEL
    return d


def dump(path, obj):
    from pathlib import Path

    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, default=float) + "\n")
