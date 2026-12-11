"""WP4/WP5/WP12 mathematics: floors, corrected gaps, residual variance, planning, headroom, intervals.

Labels used throughout (WP4 9.8):
  IDENTIFIED  population functional under stated assumptions
  ESTIMATE    finite-sample estimate of such a functional
  BOUND       lower/upper bound
  EMPIRICAL   empirical predictor performance
  ORACLE_SIM  simulation-only oracle
None of these functions claims novelty: they are conditional-variance identities and
standard unbiased-variance corrections applied to the BACH design.
"""

from __future__ import annotations

import math
from collections import defaultdict

import numpy as np

EPS = 1e-6


# ------------------------------------------------------------------ scoring rules
def brier(y, f):
    y, f = np.asarray(y, float), np.asarray(f, float)
    return float(np.mean((y - f) ** 2))


def log_loss(y, f, eps=1e-4):
    y, f = np.asarray(y, float), np.clip(np.asarray(f, float), eps, 1 - eps)
    return float(-np.mean(y * np.log(f) + (1 - y) * np.log(1 - f)))


def ece(y, f, bins=5):
    y, f = np.asarray(y, float), np.asarray(f, float)
    edges = np.linspace(0, 1, bins + 1)
    total = 0.0
    rows = []
    for i in range(bins):
        m = (f >= edges[i]) & ((f < edges[i + 1]) if i < bins - 1 else (f <= 1))
        if m.any():
            total += m.mean() * abs(y[m].mean() - f[m].mean())
            rows.append(dict(lo=edges[i], hi=edges[i + 1], n=int(m.sum()),
                             mean_forecast=float(f[m].mean()), observed=float(y[m].mean())))
    return float(total), rows


def residual_variance(y, g):
    """Centered residual variance S^2_{Y-g} (ddof=1), the quantity governing augmentation."""
    r = np.asarray(y, float) - np.asarray(g, float)
    return float(np.var(r, ddof=1)) if len(r) > 1 else float("nan")


# ------------------------------------------------------------------ P1 decomposition
def brier_decomposition(y, f, x_groups):
    """Exact finite-population identity: mean (Y-f)^2 = mean Var(Y|X) + mean (mu_X - f)^2,
    valid when f is constant within each X group (f is a function of X)."""
    y, f = np.asarray(y, float), np.asarray(f, float)
    groups = defaultdict(list)
    for i, g in enumerate(x_groups):
        groups[g].append(i)
    within, between = 0.0, 0.0
    for idx in groups.values():
        idx = np.asarray(idx)
        mu = y[idx].mean()
        within += np.sum((y[idx] - mu) ** 2)
        between += np.sum((mu - f[idx]) ** 2)
    n = len(y)
    return dict(brier=brier(y, f), within=within / n, between=between / n,
                identity_residual=brier(y, f) - (within + between) / n)


# ------------------------------------------------------------------ P2 replicate floor
def cell_floor(cells, weights="replicates"):
    """cells: list of dict(k=int, s=int) (replicates, successes).
    R_cell = sum_c w_c * k_c/(k_c-1) * p_c(1-p_c). Unbiased per cell under iid replicates.
    Cells with k<2 are excluded and reported. Weights: 'replicates' (execution-weighted
    population) or 'equal' (cell-weighted)."""
    use = [c for c in cells if c["k"] >= 2]
    dropped = [c for c in cells if c["k"] < 2]
    if not use:
        return dict(label="ESTIMATE", estimate=float("nan"), cells_used=0, cells_dropped=len(dropped))
    k = np.array([c["k"] for c in use], float)
    s = np.array([c["s"] for c in use], float)
    p = s / k
    w = k / k.sum() if weights == "replicates" else np.ones_like(k) / len(k)
    terms = k / (k - 1) * p * (1 - p)
    est = float(np.sum(w * terms))
    # Analytic sampling variance is design-specific; we report a cell-level bootstrap SE
    # (resampling replicates within cells) as the uncertainty measure.
    return dict(label="ESTIMATE", estimate=est, cells_used=len(use), cells_dropped=len(dropped),
                per_cell=terms.tolist(), weights=w.tolist())


def cell_floor_bootstrap(cells, B=2000, seed=0, weights="replicates"):
    rng = np.random.default_rng(seed)
    use = [c for c in cells if c["k"] >= 2]
    if not use:
        return dict(se=float("nan"), lo=float("nan"), hi=float("nan"))
    draws = []
    for _ in range(B):
        boot = [dict(k=c["k"], s=int(rng.binomial(c["k"], c["s"] / c["k"]))) for c in use]
        draws.append(cell_floor(boot, weights)["estimate"])
    d = np.array(draws)
    est = cell_floor(use, weights)["estimate"]
    se = float(d.std(ddof=1))
    # F1 fix (WP13 coverage study): the percentile interval is centred on the plug-in floor
    # sum w p(1-p), which is biased low, and under-covers. The registered interval is now the
    # centred normal interval est +/- 1.96 SE_boot (truncated at 0); the percentile interval is
    # retained only for the preserved negative result.
    return dict(se=se, lo=max(0.0, est - 1.959964 * se), hi=est + 1.959964 * se,
                percentile_lo=float(np.quantile(d, 0.025)), percentile_hi=float(np.quantile(d, 0.975)),
                interval="centred normal with parametric-bootstrap SE",
                note="parametric bootstrap within cells; does not capture cell-sampling variance")


def group_floor(y, groups):
    """Estimated Bayes Brier floor for an information representation phi (groups = phi(case)):
    sum_g (n_g/n) * n_g/(n_g-1) * pbar_g(1-pbar_g). Valid when cases in a group are iid draws
    from the registered population mixture for that group (the archive's mix defines it)."""
    y = np.asarray(y, float)
    by = defaultdict(list)
    for i, g in enumerate(groups):
        by[g].append(y[i])
    n, tot, dropped = len(y), 0.0, 0
    for vals in by.values():
        m = len(vals)
        if m < 2:
            dropped += 1
            continue
        p = float(np.mean(vals))
        tot += (m / n) * m / (m - 1) * p * (1 - p)
    return dict(label="ESTIMATE", estimate=tot, groups=len(by), singleton_groups=dropped)


def corrected_gap(cells, forecasts, weights="replicates"):
    """G_hat(f) = sum_c w_c [ (f_c - p_c)^2 - p_c(1-p_c)/(k_c-1) ], an unbiased estimate of
    sum_c w_c (f_c - p_c^true)^2 for forecasts frozen independently of the outcomes.
    Negative values are kept (sampling variation)."""
    use = [(c, f) for c, f in zip(cells, forecasts) if c["k"] >= 2]
    k = np.array([c["k"] for c, _ in use], float)
    p = np.array([c["s"] / c["k"] for c, _ in use], float)
    f = np.array([f for _, f in use], float)
    w = k / k.sum() if weights == "replicates" else np.ones_like(k) / len(k)
    terms = (f - p) ** 2 - p * (1 - p) / (k - 1)
    return dict(label="ESTIMATE", estimate=float(np.sum(w * terms)), naive=float(np.sum(w * (f - p) ** 2)),
                negative=bool(np.sum(w * terms) < 0), cells_used=len(use))


def corrected_excess_gap(pairs, d, weights="equal"):
    """pairs: list of (cellT, cellC) with independent arm samples; d: forecast contrasts f_T - f_C.
    G_hat_Delta = sum w [ (d - Dhat)^2 - pT(1-pT)/(kT-1) - pC(1-pC)/(kC-1) ]."""
    terms = []
    for (t, c), dc in zip(pairs, d):
        if t["k"] < 2 or c["k"] < 2:
            continue
        pt, pc = t["s"] / t["k"], c["s"] / c["k"]
        terms.append((dc - (pt - pc)) ** 2 - pt * (1 - pt) / (t["k"] - 1) - pc * (1 - pc) / (c["k"] - 1))
    if not terms:
        return dict(label="ESTIMATE", estimate=float("nan"), pairs_used=0)
    return dict(label="ESTIMATE", estimate=float(np.mean(terms)), pairs_used=len(terms))


def explainable_share(cells):
    """R2_cell = 1 - R_cell / Var(Y), Var(Y) = pbar(1-pbar) under the replicate-weighted population."""
    k = np.array([c["k"] for c in cells], float)
    s = np.array([c["s"] for c in cells], float)
    pbar = s.sum() / k.sum()
    var_y = pbar * (1 - pbar) * k.sum() / (k.sum() - 1)
    fl = cell_floor(cells)["estimate"]
    if var_y < 0.01:
        return dict(label="ESTIMATE", estimate=None, var_y=var_y, status="DEGENERATE_DENOMINATOR")
    return dict(label="ESTIMATE", estimate=1 - fl / var_y, var_y=var_y, status="OK",
                note="ratio estimator; not unbiased; not the achievable share of any gray-box agent")


# ------------------------------------------------------------------ WP5 verification planning
def design_variance(n, N, s2):
    return (1 / n - 1 / N) * s2


def planning_n(N, s2, w, z=1.959964):
    """Finite-population normal-approximation planning size for half-width w."""
    return N * z * z * s2 / (N * w * w + z * z * s2)


def augmented_estimate(y_sample, g_sample, g_pool):
    return float(np.mean(g_pool) + np.mean(np.asarray(y_sample) - np.asarray(g_sample)))


# ------------------------------------------------------------------ WP12 headroom
def headroom_closure(r0, rt, floor, floor_label, min_denominator=0.01):
    num = r0 - rt
    den = r0 - floor
    if den < min_denominator:
        return dict(absolute_gain=num, closure=None, status="UNSTABLE_DENOMINATOR", denominator=den,
                    floor_label=floor_label)
    return dict(absolute_gain=num, closure=num / den, status="OK", denominator=den,
                floor_label=floor_label, note="not truncated to [0,1]")


# ------------------------------------------------------------------ intervals
def wilson(s, n, z=1.959964):
    if n == 0:
        return (float("nan"), float("nan"))
    p = s / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def newcombe_diff(s1, n1, s2, n2, z=1.959964):
    """Newcombe hybrid-score interval for p1 - p2 (independent binomials)."""
    p1, p2 = s1 / n1, s2 / n2
    l1, u1 = wilson(s1, n1, z)
    l2, u2 = wilson(s2, n2, z)
    d = p1 - p2
    lo = d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    hi = d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return (lo, hi)


def agresti_caffo(s1, n1, s2, n2, z=1.959964):
    p1, p2 = (s1 + 1) / (n1 + 2), (s2 + 1) / (n2 + 2)
    se = math.sqrt(p1 * (1 - p1) / (n1 + 2) + p2 * (1 - p2) / (n2 + 2))
    return (p1 - p2 - z * se, p1 - p2 + z * se)


def clopper_pearson(s, n, alpha=0.05):
    from scipy.stats import beta

    lo = 0.0 if s == 0 else float(beta.ppf(alpha / 2, s, n - s + 1))
    hi = 1.0 if s == n else float(beta.ppf(1 - alpha / 2, s + 1, n - s))
    return (lo, hi)


def cluster_bootstrap_diff(loss_a, loss_b, clusters, B=4000, seed=0):
    """Paired loss difference mean(loss_a - loss_b) with cluster resampling."""
    rng = np.random.default_rng(seed)
    a, b = np.asarray(loss_a, float), np.asarray(loss_b, float)
    by = defaultdict(list)
    for i, c in enumerate(clusters):
        by[c].append(i)
    keys = list(by)
    idx = [np.asarray(by[k]) for k in keys]
    point = float(np.mean(a - b))
    if len(keys) < 2:
        return dict(mean=point, lo=float("nan"), hi=float("nan"), clusters=len(keys))
    draws = []
    for _ in range(B):
        pick = rng.integers(0, len(keys), len(keys))
        ii = np.concatenate([idx[j] for j in pick])
        draws.append(np.mean(a[ii] - b[ii]))
    d = np.array(draws)
    return dict(mean=point, lo=float(np.quantile(d, 0.025)), hi=float(np.quantile(d, 0.975)),
                clusters=len(keys), se=float(d.std(ddof=1)))
