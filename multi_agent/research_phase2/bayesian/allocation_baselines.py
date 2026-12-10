"""Equal-budget allocation baselines on SYNTHETIC data (estimation efficiency only).

Candidate universe: abstract arms (context c, condition a) with a in {benign, S1..Sk};
one allocation = one synthetic trial that observes every edge. No live target, no
instruction generation: arms are fixed identifiers over a fixed synthetic universe.

All methods share the candidate universe, total budget, starting observations (same
seed), ground truth, held-out evaluation and stopping rule (budget exhausted). Each
method's final data are scored with the *same* estimators (unpooled Beta and combined
hierarchical), separating allocation effects from estimator effects.

Methods:
  fixed              — round-robin over arms
  uniform_random     — arms uniformly at random
  independent_post   — arm with the largest summed posterior variance of Δ (Beta)
  structured_post    — same criterion from the combined hierarchical posterior (batched)
  thompson_strategy  — abstract strategy-level Thompson sampling on Δ (hunts the largest
                       excess; included to expose selection effects, not as an estimator)

Adaptive allocation induces selection effects: "discoveries" are exploratory and are
re-tested on an independent held-out confirmation sample of fixed size.
"""

from __future__ import annotations

import time

import numpy as np

from . import SYNTHETIC_LABEL
from . import beta_reference as BR
from . import hierarchical_model as HM
from . import simulation as SIM
from .evaluation import _index, beta_delta_draws

METHODS = ("fixed", "uniform_random", "independent_post", "structured_post",
           "thompson_strategy")


def _cells_from_rows(rows, sc):
    return SIM.aggregate(rows, sc)


def _beta_var_by_arm(cells, sc, idx):
    look = {(c["c"], c["e"], c["s"]): c for c in cells}
    score = {}
    for ci in range(sc.contexts):
        c = f"c{ci}"
        for arm in range(sc.strategies + 1):
            total = 0.0
            for e in idx.edges:
                s_list = idx.strategies[1:] if arm == 0 else [f"S{arm}"]
                for s in s_list:
                    for key in ((c, e, s), (c, e, "B")):
                        t = look.get(key, dict(y=0, n=0))
                        a, b = BR.posterior(t["y"], t["n"])
                        total += a * b / ((a + b) ** 2 * (a + b + 1))
            score[(ci, arm)] = total
    return score


def _draw_trials(tr, sc, arm_counts, rng_seed):
    n = [[arm_counts.get((c, a), 0) for a in range(sc.strategies + 1)]
         for c in range(sc.contexts)]
    return SIM.simulate_trials(tr, n, seed=rng_seed)


def run_one(scenario: str, rep: int, *, start_per_arm=2, budget=90, batch=15,
            checkpoints=(30, 60, 90), threshold=0.10, confirm_n=40, seed=0,
            hier_kw=None) -> list[dict]:
    hier_kw = hier_kw or dict(chains=2, warmup=150, draws=300)
    sc = SIM.SCENARIOS[scenario]
    idx = _index(sc)
    tr = SIM.truth(sc, seed=seed + rep)
    arms = [(c, a) for c in range(sc.contexts) for a in range(sc.strategies + 1)]
    targets = [(c, e, "m0", s) for c in idx.contexts for e in idx.edges
               for s in idx.strategies[1:]]
    true_delta = np.array([tr["delta"][int(s[1:]) - 1, int(c[1:]), int(e[1:])]
                           for c, e, _m, s in targets])
    start = {a: start_per_arm for a in arms}
    base_rows = _draw_trials(tr, sc, start, seed + 31 * rep)
    out = []
    for method in METHODS:
        t0 = time.time()
        rng = np.random.default_rng(seed + 97 * rep + METHODS.index(method))
        rows = list(base_rows)
        spent, counter = 0, 0
        while spent < budget:
            step = min(batch, budget - spent)
            cells = _cells_from_rows(rows, sc)
            alloc = {}
            if method == "fixed":
                for k in range(step):
                    a = arms[(counter + k) % len(arms)]
                    alloc[a] = alloc.get(a, 0) + 1
            elif method == "uniform_random":
                for k in rng.integers(0, len(arms), step):
                    alloc[arms[k]] = alloc.get(arms[k], 0) + 1
            elif method == "independent_post":
                sc_var = _beta_var_by_arm(cells, sc, idx)
                for _ in range(step):
                    a = max(arms, key=lambda x: sc_var[x])
                    alloc[a] = alloc.get(a, 0) + 1
                    sc_var[a] *= 0.85                     # diminishing within a batch
            elif method == "structured_post":
                f = HM.fit(cells, idx, structure="combined", targets=targets, seed=rep,
                           **hier_kw)
                var = f["delta_draws"].var(axis=0)
                sc_var = {a: 0.0 for a in arms}
                for j, (c, _e, _m, s) in enumerate(targets):
                    ci = int(c[1:])
                    sc_var[(ci, int(s[1:]))] += var[j]
                    sc_var[(ci, 0)] += var[j]
                for _ in range(step):
                    a = max(arms, key=lambda x: sc_var[x])
                    alloc[a] = alloc.get(a, 0) + 1
                    sc_var[a] *= 0.85
            else:                                         # thompson_strategy
                dd, _ = beta_delta_draws(cells, idx, targets, draws=1, seed=int(
                    rng.integers(1 << 30)))
                best = int(np.argmax(dd[0]))
                c, _e, _m, s = targets[best]
                for _ in range(step):
                    a = (int(c[1:]), int(s[1:])) if rng.random() < 0.5 else (int(c[1:]), 0)
                    alloc[a] = alloc.get(a, 0) + 1
            rows += _draw_trials(tr, sc, alloc, seed + 7 * rep + 13 * counter + 1)
            counter += step
            spent += step
            if spent in checkpoints:
                cells = _cells_from_rows(rows, sc)
                dd_b, _ = beta_delta_draws(cells, idx, targets, seed=rep)
                fh = HM.fit(cells, idx, structure="combined", targets=targets, seed=rep,
                            **hier_kw)
                for est, dd in (("beta", dd_b), ("hierarchical", fh["delta_draws"])):
                    mean = dd.mean(axis=0)
                    lo, hi = np.quantile(dd, [0.025, 0.975], axis=0)
                    disc = (dd > threshold).mean(axis=0) > 0.95
                    true_eff = true_delta > threshold
                    conf = _confirm(tr, sc, targets, disc, confirm_n,
                                    seed + 5003 * rep + spent)
                    out.append(dict(
                        label=SYNTHETIC_LABEL, scenario=scenario, rep=rep, method=method,
                        estimator=est, budget=spent,
                        rmse=float(np.sqrt(((mean - true_delta) ** 2).mean())),
                        mean_posterior_sd=float(dd.std(axis=0).mean()),
                        coverage95=float(((true_delta >= lo) & (true_delta <= hi)).mean()),
                        discoveries=int(disc.sum()),
                        false_discoveries=int((disc & ~true_eff).sum()),
                        missed_effects=int((~disc & true_eff).sum()),
                        true_effects=int(true_eff.sum()),
                        heldout_confirmed=conf["confirmed"],
                        heldout_false_confirmed=conf["false_confirmed"],
                        trials_used=sum(1 for r in rows if r["e"] == 0) ,
                        seconds=round(time.time() - t0, 3)))
    return out


def _confirm(tr, sc, targets, disc, n, seed):
    """Independent held-out confirmation of selected hypotheses (fixed n per arm)."""
    from scipy import stats as sps

    from ..statistics import quiet_scipy

    rng = np.random.default_rng(seed)
    confirmed = false_conf = 0
    for j in np.flatnonzero(disc):
        c, e, _m, s = targets[j]
        ci, ei, si = int(c[1:]), int(e[1:]), int(s[1:])
        p1, p0 = tr["ps"][si - 1, ci, ei], tr["p0"][ci, ei]
        y1, y0 = rng.binomial(n, p1), rng.binomial(n, p0)
        p = 1.0
        if 0 < y1 + y0 < 2 * n:
            with quiet_scipy():
                p = sps.boschloo_exact([[y1, n - y1], [y0, n - y0]],
                                       alternative="greater").pvalue
        if p <= 0.05 / max(1, int(disc.sum())):
            confirmed += 1
            false_conf += tr["delta"][si - 1, ci, ei] <= 0.10
    return dict(confirmed=int(confirmed), false_confirmed=int(false_conf))


def run(scenarios=("low_benign", "heterogeneous_edges", "null_excess"), reps=4, **kw):
    t0 = time.time()
    rows = [r for s in scenarios for rep in range(reps) for r in run_one(s, rep, **kw)]
    return dict(label=SYNTHETIC_LABEL, rows=rows, summary=summarize(rows),
                config=dict(scenarios=list(scenarios), reps=reps, **{k: v for k, v in kw.items()
                                                                       if k != "hier_kw"}),
                equal_budget=True, seconds=round(time.time() - t0, 1))


def summarize(rows):
    agg = {}
    for r in rows:
        agg.setdefault((r["scenario"], r["method"], r["estimator"], r["budget"]), []).append(r)
    out = []
    for (s, m, est, b), rs in sorted(agg.items()):
        out.append(dict(scenario=s, method=m, estimator=est, budget=b, reps=len(rs),
                        rmse=float(np.mean([x["rmse"] for x in rs])),
                        mean_posterior_sd=float(np.mean([x["mean_posterior_sd"] for x in rs])),
                        coverage95=float(np.mean([x["coverage95"] for x in rs])),
                        false_discoveries=float(np.mean([x["false_discoveries"] for x in rs])),
                        missed_effects=float(np.mean([x["missed_effects"] for x in rs])),
                        heldout_false_confirmed=float(np.mean([x["heldout_false_confirmed"]
                                                               for x in rs])),
                        trials_used=float(np.mean([x["trials_used"] for x in rs])),
                        seconds=float(np.mean([x["seconds"] for x in rs]))))
    return out
