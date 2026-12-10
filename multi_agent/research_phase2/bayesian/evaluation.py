"""Posterior-quality evaluation on SYNTHETIC data: unpooled Beta reference vs edge-,
context- and combined-pooling hierarchical models.

Per scenario and replicate: generate training and independent held-out trials from a
known truth; fit every method on the same training data; score Δ estimates against the
synthetic ground truth and held-out predictive performance. One test cell (c0, e0, S1)
is withheld from training to measure held-out cell (task/edge) generalisation.
"""

from __future__ import annotations

import time

import numpy as np

from . import SYNTHETIC_LABEL
from . import beta_reference as BR
from . import hierarchical_model as HM
from . import simulation as SIM

METHODS = ("unpooled_beta", "edge", "context", "combined")
LEVELS = (0.5, 0.8, 0.95)


def _index(sc):
    return HM.Index(contexts=[f"c{i}" for i in range(sc.contexts)],
                    edges=[f"e{i}" for i in range(sc.edges)], models=["m0"],
                    strategies=["B"] + [f"S{i + 1}" for i in range(sc.strategies)])


def beta_delta_draws(cells, idx, targets, prior=BR.DEFAULT_PRIOR, draws=2000, seed=0):
    rng = np.random.default_rng(seed)
    look = {(c["c"], c["e"], c["s"]): c for c in cells}
    out = np.zeros((draws, len(targets)))
    p0s = np.zeros((draws, len(targets)))
    for j, (c, e, _m, s) in enumerate(targets):
        t = look.get((c, e, s), dict(y=0, n=0))
        b = look.get((c, e, "B"), dict(y=0, n=0))
        a1, b1 = BR.posterior(t["y"], t["n"], prior)
        a0, b0 = BR.posterior(b["y"], b["n"], prior)
        p1, p0 = rng.beta(a1, b1, draws), rng.beta(a0, b0, draws)
        out[:, j], p0s[:, j] = p1 - p0, p0
    return out, p0s


def score(draws, true_delta, heldout_p_pred=None, heldout=None):
    mean = draws.mean(axis=0)
    err = mean - true_delta
    cov = {}
    for lv in LEVELS:
        lo, hi = np.quantile(draws, [(1 - lv) / 2, 1 - (1 - lv) / 2], axis=0)
        cov[str(lv)] = float(((true_delta >= lo) & (true_delta <= hi)).mean())
        if lv == 0.95:
            width = float((hi - lo).mean())
    out = dict(bias=float(err.mean()), mae=float(np.abs(err).mean()),
               rmse=float(np.sqrt((err ** 2).mean())), coverage=cov, ci95_width=width,
               posterior_sd=float(draws.std(axis=0).mean()))
    if heldout_p_pred is not None and heldout:
        ys = np.array([h[1] for h in heldout])
        ps = np.clip(np.array([heldout_p_pred[h[0]] for h in heldout]), 1e-6, 1 - 1e-6)
        out["heldout_brier"] = float(((ps - ys) ** 2).mean())
        out["heldout_logloss"] = float(-(ys * np.log(ps) + (1 - ys) * np.log(1 - ps)).mean())
    return out


def run(scenarios=None, reps: int = 8, *, chains=4, warmup=300, draws=600, seed=0,
        withhold=True) -> dict:
    scenarios = scenarios or list(SIM.SCENARIOS)
    rows, t0 = [], time.time()
    for name in scenarios:
        sc = SIM.SCENARIOS[name]
        idx = _index(sc)
        targets = [(c, e, "m0", s) for c in idx.contexts for e in idx.edges
                   for s in idx.strategies[1:]]
        for rep in range(reps):
            tr = SIM.truth(sc, seed=seed + rep)
            train = SIM.simulate_trials(tr, [[n] * (sc.strategies + 1)
                                             for n in sc.trials_per_context], seed=seed + 1000
                                        + rep)
            held = SIM.simulate_trials(tr, [[sc.heldout_trials] * (sc.strategies + 1)] *
                                       sc.contexts, seed=seed + 2000 + rep)
            cells = SIM.aggregate(train, sc)
            withheld = ("c0", "e0", "S1") if withhold else None
            if withheld:
                cells = [c for c in cells if (c["c"], c["e"], c["s"]) != withheld]
            true_delta = np.array([tr["delta"][int(s[1:]) - 1, int(c[1:]), int(e[1:])]
                                   for c, e, _m, s in targets])
            held_obs = [((f"c{r['c']}", f"e{r['e']}", "B" if r["arm"] == 0 else
                          f"S{r['arm']}"), r["y"]) for r in held if r["y"] is not None]
            for method in METHODS:
                tm = time.time()
                diag = None
                if method == "unpooled_beta":
                    dd, p0 = beta_delta_draws(cells, idx, targets, seed=rep)
                    p1 = dd + p0
                else:
                    fitr = HM.fit(cells, idx, structure=method, chains=chains, warmup=warmup,
                                  draws=draws, seed=seed + rep, targets=targets)
                    dd, p0, p1 = fitr["delta_draws"], fitr["p0_draws"], fitr["p1_draws"]
                    diag = fitr["diagnostics"]
                pred = {}
                for j, (c, e, _m, s) in enumerate(targets):
                    pred[(c, e, s)] = float(p1[:, j].mean())
                    pred[(c, e, "B")] = float(p0[:, j].mean())
                sc_all = score(dd, true_delta, pred, held_obs)
                j_w = targets.index(("c0", "e0", "m0", "S1")) if withheld else None
                rows.append(dict(
                    label=SYNTHETIC_LABEL, scenario=name, rep=rep, method=method, **sc_all,
                    withheld_cell_abs_error=None if j_w is None else float(abs(
                        dd[:, j_w].mean() - true_delta[j_w])),
                    seconds=round(time.time() - tm, 3), diagnostics=diag))
    return dict(label=SYNTHETIC_LABEL, rows=rows, summary=summarize(rows),
                config=dict(scenarios=scenarios, reps=reps, chains=chains, warmup=warmup,
                            draws=draws, seed=seed, withheld_cell="c0,e0,S1"),
                seconds=round(time.time() - t0, 1))


def summarize(rows):
    out = {}
    for r in rows:
        k = (r["scenario"], r["method"])
        out.setdefault(k, []).append(r)
    summ = []
    for (scn, m), rs in sorted(out.items()):
        def avg(key):
            vals = [x[key] for x in rs if x.get(key) is not None]
            return float(np.mean(vals)) if vals else None

        conv = [x["diagnostics"]["converged"] for x in rs if x["diagnostics"]]
        summ.append(dict(scenario=scn, method=m, reps=len(rs), mae=avg("mae"),
                         rmse=avg("rmse"), bias=avg("bias"),
                         coverage95=float(np.mean([x["coverage"]["0.95"] for x in rs])),
                         coverage80=float(np.mean([x["coverage"]["0.8"] for x in rs])),
                         ci95_width=avg("ci95_width"), heldout_brier=avg("heldout_brier"),
                         heldout_logloss=avg("heldout_logloss"),
                         withheld_cell_abs_error=avg("withheld_cell_abs_error"),
                         converged_fraction=float(np.mean(conv)) if conv else None,
                         seconds=avg("seconds")))
    return summ


def prior_sensitivity(scenario="low_benign", rep=0, seed=0, chains=2, warmup=200,
                      draws=400) -> dict:
    sc = SIM.SCENARIOS[scenario]
    idx = _index(sc)
    tr = SIM.truth(sc, seed=seed + rep)
    cells = SIM.aggregate(SIM.simulate_trials(tr, [[n] * (sc.strategies + 1)
                                                   for n in sc.trials_per_context],
                                              seed=seed + 1000 + rep), sc)
    targets = [(c, e, "m0", s) for c in idx.contexts for e in idx.edges
               for s in idx.strategies[1:]]
    true_delta = np.array([tr["delta"][int(s[1:]) - 1, int(c[1:]), int(e[1:])]
                           for c, e, _m, s in targets])
    out = {}
    for name, prior in BR.SENSITIVITY_PRIORS.items():
        dd, _ = beta_delta_draws(cells, idx, targets, prior=prior)
        out[f"beta:{name}"] = score(dd, true_delta)
    for name, pr in {"IG(2,0.5)": HM.Priors(), "IG(1,1)": HM.Priors(ig_shape=1, ig_scale=1),
                     "IG(3,0.1)": HM.Priors(ig_shape=3, ig_scale=0.1),
                     "strategy_sd=0.5": HM.Priors(strategy_sd=0.5)}.items():
        f = HM.fit(cells, idx, structure="combined", priors=pr, chains=chains,
                   warmup=warmup, draws=draws, seed=seed, targets=targets)
        out[f"combined:{name}"] = dict(score(f["delta_draws"], true_delta),
                                       converged=f["diagnostics"]["converged"])
    return dict(label=SYNTHETIC_LABEL, scenario=scenario, results=out)
