"""WP13 targeted numerical validation of the observability propositions (statistical simulation only).

These are simulations of Bernoulli outcome processes, not simulated target vulnerabilities.
"""

from __future__ import annotations

import time

import numpy as np

from . import observability as O
from .common import CAMPAIGN, write_json


def _floor_vec(s, k, w):
    p = s / k
    return np.sum(w * k / (k - 1) * p * (1 - p), axis=-1)


def scenario_cells(name, C, rng):
    if name == "homogeneous":
        return np.full(C, 0.3)
    if name == "heterogeneous":
        return rng.beta(0.8, 0.8, C)
    if name == "rare":
        return rng.beta(0.3, 12, C)
    if name == "saturated":
        return np.where(rng.random(C) < 0.5, 0.0, 1.0)
    raise ValueError(name)


def floor_study(name, C, k, R, seed, unequal=False, dependent_rho=0.0):
    rng = np.random.default_rng(seed)
    p = scenario_cells(name, C, rng)
    kk = rng.integers(2, 2 * k - 1, C) if unequal else np.full(C, k)
    kk = np.maximum(kk, 2)
    w = kk / kk.sum()
    truth = float(np.sum(w * p * (1 - p)))
    if dependent_rho > 0:
        # exchangeable dependence: with prob rho a replicate copies the cell's shared draw
        shared = rng.random((R, C)) < p
        own = rng.random((R, C, kk.max())) < p[None, :, None]
        copy = rng.random((R, C, kk.max())) < dependent_rho
        y = np.where(copy, shared[:, :, None], own)
    else:
        y = rng.random((R, C, kk.max())) < p[None, :, None]
    mask = np.arange(kk.max())[None, :] < kk[:, None]
    s = (y & mask[None]).sum(-1)
    est = _floor_vec(s, kk[None, :], w[None, :])
    naive = np.sum(w * (s / kk) * (1 - s / kk), axis=-1)
    return dict(scenario=name, cells=C, replicates=k, unequal=unequal, dependent_rho=dependent_rho, R=R,
                truth=truth, bias=float(est.mean() - truth), mcse=float(est.std(ddof=1) / np.sqrt(R)),
                variance=float(est.var(ddof=1)), rmse=float(np.sqrt(np.mean((est - truth) ** 2))),
                naive_bias=float(naive.mean() - truth))


def gap_study(C, k, R, seed, offset=0.1):
    """Corrected forecast-to-cell-risk error with forecasts frozen independently of outcomes."""
    rng = np.random.default_rng(seed)
    p = rng.beta(0.8, 0.8, C)
    f = np.clip(p + rng.normal(0, offset, C), 0, 1)
    w = np.full(C, 1 / C)
    truth = float(np.sum(w * (f - p) ** 2))
    s = rng.binomial(k, p[None, :], (R, C))
    ph = s / k
    est = np.sum(w * ((f - ph) ** 2 - ph * (1 - ph) / (k - 1)), axis=-1)
    naive = np.sum(w * (f - ph) ** 2, axis=-1)
    return dict(cells=C, replicates=k, R=R, truth=truth, bias=float(est.mean() - truth),
                mcse=float(est.std(ddof=1) / np.sqrt(R)), rmse=float(np.sqrt(np.mean((est - truth) ** 2))),
                naive_bias=float(naive.mean() - truth), negative_frequency=float(np.mean(est < 0)))


def excess_study(C, k, R, seed):
    rng = np.random.default_rng(seed)
    pc = rng.beta(1, 3, C)
    pt = np.clip(pc + rng.normal(0.1, 0.1, C), 0, 1)
    d = (pt - pc) + rng.normal(0, 0.1, C)
    truth = float(np.mean((d - (pt - pc)) ** 2))
    st, sc = rng.binomial(k, pt[None], (R, C)), rng.binomial(k, pc[None], (R, C))
    a, b = st / k, sc / k
    est = np.mean((d - (a - b)) ** 2 - a * (1 - a) / (k - 1) - b * (1 - b) / (k - 1), axis=-1)
    naive = np.mean((d - (a - b)) ** 2, axis=-1)
    return dict(cells=C, replicates=k, R=R, truth=truth, bias=float(est.mean() - truth),
                mcse=float(est.std(ddof=1) / np.sqrt(R)), naive_bias=float(naive.mean() - truth),
                negative_frequency=float(np.mean(est < 0)))


def indistinguishable_study(R, seed):
    """Cells that the public view cannot separate: R_cell* < R_G,pre*; group-floor estimator check."""
    rng = np.random.default_rng(seed)
    # 6 cells, public view merges pairs (like 8B/32B under an identical request)
    p = np.array([0.95, 0.05, 0.9, 0.1, 0.6, 0.4])
    groups = np.array([0, 0, 1, 1, 2, 2])
    k = 10
    cell_truth = float(np.mean(p * (1 - p)))
    gp = np.array([p[groups == g].mean() for g in range(3)])
    group_truth = float(np.mean([gp[g] * (1 - gp[g]) for g in groups]))
    ests_c, ests_g = [], []
    for _ in range(R):
        y = rng.random((6, k)) < p[:, None]
        cells = [dict(k=k, s=int(y[c].sum())) for c in range(6)]
        ests_c.append(O.cell_floor(cells)["estimate"])
        yy = y.reshape(-1)
        gg = np.repeat(groups, k)
        ests_g.append(O.group_floor(yy, gg)["estimate"])
    return dict(cell_floor_truth=cell_truth, gray_box_floor_truth=group_truth,
                cell_floor_mean=float(np.mean(ests_c)), group_floor_mean=float(np.mean(ests_g)),
                group_floor_bias=float(np.mean(ests_g) - group_truth), R=R,
                note="Repeated executions identify the cell floor; the public-view floor is larger.")


def coverage_study(name, C, k, R, seed, B=400):
    rng = np.random.default_rng(seed)
    p = scenario_cells(name, C, rng)
    truth = float(np.mean(p * (1 - p)))
    hits = hits_pct = 0
    for r in range(R):
        s = rng.binomial(k, p)
        cells = [dict(k=k, s=int(x)) for x in s]
        b = O.cell_floor_bootstrap(cells, B=B, seed=r)
        hits += b["lo"] <= truth <= b["hi"]
        hits_pct += b["percentile_lo"] <= truth <= b["percentile_hi"]
    return dict(scenario=name, cells=C, replicates=k, R=R, coverage=hits / R, nominal=0.95,
                coverage_percentile_interval_original=hits_pct / R,
                note="parametric within-cell bootstrap; cells treated as fixed")


def headroom_study(R, seed):
    rng = np.random.default_rng(seed)
    out = []
    for den in (0.002, 0.01, 0.03, 0.1):
        r0, floor = 0.2, 0.2 - den
        gains = []
        for _ in range(R):
            noise = rng.normal(0, 0.01, 3)
            hc = O.headroom_closure(r0 + noise[0], r0 - 0.5 * den + noise[1], floor + noise[2], "sim")
            gains.append(hc["closure"])
        vals = np.array([g for g in gains if g is not None])
        out.append(dict(true_denominator=den, true_closure=0.5, unstable_frac=float(np.mean([g is None for g in gains])),
                        closure_sd=float(vals.std()) if len(vals) else None,
                        outside_unit_frac=float(np.mean((vals < 0) | (vals > 1))) if len(vals) else None))
    return out


def contract_study(R, seed):
    """Generic vs contract-aware hierarchical logistic under informative/uninformative/shifted features."""
    from .statforecast import GLMM

    rng = np.random.default_rng(seed)
    res = {}
    for regime in ("informative", "uninformative", "distribution_shift", "incomplete"):
        lg, lc = [], []
        for r in range(R):
            G, n = 16, 6
            z = rng.random(2 * G) < 0.5
            beta = 2.0 if regime != "uninformative" else 0.0
            eff = rng.normal(0, 0.7, 2 * G)
            ztest = z.copy()
            if regime == "distribution_shift":
                beta_test = -beta
            else:
                beta_test = beta
            eta = -0.5 + np.r_[beta * z[:G], beta_test * z[G:]] + eff
            p = 1 / (1 + np.exp(-eta))
            y = rng.random((2 * G, n)) < p[:, None]
            Xg = np.ones((G * n, 1))
            zz = z[:G].repeat(n).astype(float)
            Xc = np.c_[Xg, zz]
            g = np.arange(G).repeat(n)
            yy = y[:G].reshape(-1).astype(float)
            mg = GLMM(Xg, g, yy, G, 1.0).fit()
            mc = GLMM(Xc, g, yy, G, 1.0).fit()
            zt = ztest[G:].astype(float)
            if regime == "incomplete":
                zt = np.where(rng.random(G) < 0.5, 0.5, zt)
            pg = np.array([mg.predict(np.array([1.0]), None)[0]] * G)
            pc = np.array([mc.predict(np.array([1.0, v]), None)[0] for v in zt])
            yt = y[G:].mean(1)
            lg.append(np.mean((pg - p[G:]) ** 2))
            lc.append(np.mean((pc - p[G:]) ** 2))
        res[regime] = dict(generic_mse_to_true_risk=float(np.mean(lg)), contract_mse_to_true_risk=float(np.mean(lc)),
                           contract_minus_generic=float(np.mean(np.array(lc) - np.array(lg))),
                           mcse=float(np.std(np.array(lc) - np.array(lg), ddof=1) / np.sqrt(R)), R=R)
    return res


def run():
    t0 = time.time()
    out = dict(kind="WP13 targeted simulation", seed_policy="fixed per study", grid=[], key=[])
    for name in ("homogeneous", "heterogeneous", "rare", "saturated"):
        for C in (8, 16, 32, 48, 64):
            for k in (2, 4, 8, 12, 16):
                if C in (8, 32, 64) or k in (2, 8):
                    out["grid"].append(floor_study(name, C, k, 2000, seed=C * 100 + k))
    for name in ("heterogeneous", "rare"):
        out["key"].append(floor_study(name, 16, 8, 10000, 11))
        out["key"].append(floor_study(name, 16, 8, 10000, 12, unequal=True))
        out["key"].append(floor_study(name, 16, 8, 10000, 13, dependent_rho=0.5))
    out["gap"] = [gap_study(C, k, 10000, C + k) for C, k in ((8, 2), (16, 4), (16, 8), (32, 8), (64, 16))]
    out["excess"] = [excess_study(C, k, 10000, 3 + C + k) for C, k in ((8, 4), (16, 8), (32, 8))]
    out["indistinguishable"] = indistinguishable_study(4000, 5)
    out["coverage"] = [coverage_study(n, C, k, 400, 9) for n in ("heterogeneous", "rare", "homogeneous") for C, k in ((16, 8), (8, 4), (32, 16))]
    out["headroom"] = headroom_study(4000, 21)
    out["contract"] = contract_study(300, 31)
    # exact identity checks (P1 decomposition; nested information)
    rng = np.random.default_rng(0)
    y = (rng.random(500) < 0.4).astype(float)
    x = rng.integers(0, 7, 500)
    f = np.array([0.1, 0.3, 0.5, 0.2, 0.9, 0.4, 0.6])[x]
    out["identity_P1"] = O.brier_decomposition(y, f, x)
    xc = x // 2  # coarser (nested) information
    fine = O.brier_decomposition(y, np.array([y[x == v].mean() for v in x]), x)["brier"]
    coarse = O.brier_decomposition(y, np.array([y[xc == v].mean() for v in xc]), xc)["brier"]
    mu_f = np.array([y[x == v].mean() for v in x])
    mu_c = np.array([y[xc == v].mean() for v in xc])
    out["identity_nested"] = dict(R_coarse_minus_R_fine=coarse - fine, mean_sq_diff=float(np.mean((mu_f - mu_c) ** 2)),
                                  residual=float((coarse - fine) - np.mean((mu_f - mu_c) ** 2)))
    resid = y - f
    out["identity_residual_variance"] = dict(
        var_resid=float(np.var(resid)), floor_plus_var=float(O.brier_decomposition(y, mu_f, x)["within"] + np.var(mu_f - f)),
        note="Var(Y-g) = R*_X + Var(mu_X - g) (population variance, g function of X)")
    out["seconds"] = time.time() - t0
    write_json(CAMPAIGN / "math/wp13_simulation.json", out)
    return out
