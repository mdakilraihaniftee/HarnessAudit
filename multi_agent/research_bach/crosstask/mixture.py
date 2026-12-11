"""WP7: configuration-mixture observability.

Notation: cells c with probabilities p_c and declared weights pi_c; a public grouping g = phi(c).
  pi_g = sum_{c in g} pi_c,   mu_g = sum_{c in g} pi_c p_c / pi_g
  R_pub(pi)  = sum_g pi_g mu_g (1 - mu_g)
             = sum_g [ sum_c pi_c p_c - (sum_c pi_c p_c)^2 / pi_g ]   (zero-weight groups contribute 0)
  R_cell(pi) = sum_c pi_c p_c (1 - p_c)
  M(pi)      = R_pub - R_cell = sum_g pi_g Var_{pi|g}(p_c)

R_pub is concave in pi: each group term is linear minus a quadratic-over-linear, and x^2/y is convex
on y > 0. R_cell is linear in pi, so M is concave too. A maximum over a compact convex feasible set is a
convex program; here it is certified by a Frank-Wolfe duality gap. A minimum is attained at a vertex
and is found by exact vertex enumeration of the box-simplex polytope (small C only).
"""

from __future__ import annotations

import itertools
import math
import time

import numpy as np
from scipy import stats


# ------------------------------------------------------------------ functionals
def groups_index(groups):
    ug = sorted(set(groups))
    return ug, [np.array([i for i, g in enumerate(groups) if g == u]) for u in ug]


def r_cell(pi, p):
    pi, p = np.asarray(pi, float), np.asarray(p, float)
    return float(np.sum(pi * p * (1 - p)))


def r_pub(pi, p, groups):
    pi, p = np.asarray(pi, float), np.asarray(p, float)
    _, idx = groups_index(groups)
    tot = 0.0
    for ii in idx:
        pg = pi[ii].sum()
        if pg <= 0:
            continue  # continuous extension: the term tends to 0 as pi_g -> 0
        s = float(np.sum(pi[ii] * p[ii]))
        tot += s - s * s / pg
    return tot


def r_pub_groupform(pi, p, groups):
    pi, p = np.asarray(pi, float), np.asarray(p, float)
    _, idx = groups_index(groups)
    tot = 0.0
    for ii in idx:
        pg = pi[ii].sum()
        if pg > 0:
            mu = float(np.sum(pi[ii] * p[ii]) / pg)
            tot += pg * mu * (1 - mu)
    return tot


def merging(pi, p, groups):
    pi, p = np.asarray(pi, float), np.asarray(p, float)
    _, idx = groups_index(groups)
    tot = 0.0
    for ii in idx:
        pg = pi[ii].sum()
        if pg > 0:
            w = pi[ii] / pg
            mu = float(np.sum(w * p[ii]))
            tot += pg * float(np.sum(w * (p[ii] - mu) ** 2))
    return tot


def grad_r_pub(pi, p, groups):
    pi, p = np.asarray(pi, float), np.asarray(p, float)
    _, idx = groups_index(groups)
    g = np.zeros_like(pi)
    for ii in idx:
        pg = pi[ii].sum()
        if pg <= 0:
            g[ii] = p[ii] * (1 - p[ii])  # one-sided derivative at the boundary
            continue
        mu = float(np.sum(pi[ii] * p[ii]) / pg)
        g[ii] = p[ii] - 2 * mu * p[ii] + mu * mu
    return g


def concavity_check(p, groups, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    C = len(p)
    worst = 0.0
    for _ in range(n):
        a, b = rng.dirichlet(np.ones(C)), rng.dirichlet(np.ones(C))
        lam = rng.uniform()
        lhs = r_pub(lam * a + (1 - lam) * b, p, groups)
        rhs = lam * r_pub(a, p, groups) + (1 - lam) * r_pub(b, p, groups)
        worst = min(worst, lhs - rhs)
        lhs = merging(lam * a + (1 - lam) * b, p, groups)
        rhs = lam * merging(a, p, groups) + (1 - lam) * merging(b, p, groups)
        worst = min(worst, lhs - rhs)
    return dict(trials=n, worst_violation=worst, concave_numerically=worst > -1e-12)


# ------------------------------------------------------------------ feasible mixture sets
def box_simplex_feasible(lo, hi):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    return bool(np.all(lo <= hi + 1e-15) and lo.sum() <= 1 + 1e-12 and hi.sum() >= 1 - 1e-12)


def lmo_box_simplex(grad, lo, hi):
    """argmax_s grad.s over {lo <= s <= hi, sum s = 1}: fill by descending gradient (exact LP solution)."""
    s = np.array(lo, float)
    rem = 1 - s.sum()
    for i in np.argsort(-grad):
        add = min(hi[i] - s[i], rem)
        s[i] += add
        rem -= add
        if rem <= 1e-15:
            break
    return s


def maximize(f, grad, lo, hi, iters=5000, tol=1e-10):
    """Frank-Wolfe on a concave f over the box-simplex; returns value + duality-gap certificate."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    if not box_simplex_feasible(lo, hi):
        return dict(status="INFEASIBLE")
    x = lmo_box_simplex(np.zeros(len(lo)), lo, hi)
    gap = math.inf
    for k in range(iters):
        g = grad(x)
        s = lmo_box_simplex(g, lo, hi)
        gap = float(g @ (s - x))
        if gap <= tol:
            break
        # exact line search on the concave 1-D restriction (golden section)
        a, b = 0.0, 1.0
        for _ in range(60):
            m1, m2 = a + (b - a) * 0.382, a + (b - a) * 0.618
            if f(x + m1 * (s - x)) < f(x + m2 * (s - x)):
                a = m1
            else:
                b = m2
        x = x + (a + b) / 2 * (s - x)
    return dict(status="CERTIFIED" if gap <= 1e-6 else "UNCERTIFIED", value=float(f(x)), argmax=x.tolist(),
                duality_gap_upper_bound_on_suboptimality=gap, iterations=k + 1)


def vertices_box_simplex(lo, hi, max_c=14):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    C = len(lo)
    if C > max_c:
        return None
    out = []
    for free in range(C):
        others = [i for i in range(C) if i != free]
        for bits in itertools.product((0, 1), repeat=C - 1):
            v = np.zeros(C)
            for i, bt in zip(others, bits):
                v[i] = hi[i] if bt else lo[i]
            v[free] = 1 - v[others].sum()
            if lo[free] - 1e-12 <= v[free] <= hi[free] + 1e-12:
                out.append(v)
    return out


def minimize_concave(f, lo, hi):
    vs = vertices_box_simplex(lo, hi)
    if vs is None:
        return dict(status="NOT_COMPUTED (too many cells for exact vertex enumeration)")
    if not vs:
        return dict(status="INFEASIBLE")
    vals = [f(v) for v in vs]
    i = int(np.argmin(vals))
    return dict(status="EXACT (vertex enumeration)", value=float(vals[i]), argmin=vs[i].tolist(), vertices=len(vs))


def within_group_box(groups, pi_group, wlo, whi):
    """Bounds for 'each configuration holds between wlo and whi of its fixed group weight'."""
    ug, idx = groups_index(groups)
    C = len(groups)
    lo, hi = np.zeros(C), np.zeros(C)
    feas = {}
    for u, ii in zip(ug, idx):
        k = len(ii)
        ok = k * wlo <= 1 + 1e-12 and k * whi >= 1 - 1e-12
        feas[u] = dict(cells=k, feasible=ok, reason=None if ok else (
            f"{k} cell(s): {k}x{whi:.2f} < 1" if k * whi < 1 else f"{k} cells: {k}x{wlo:.2f} > 1"))
        lo[ii], hi[ii] = wlo * pi_group[u], whi * pi_group[u]
    return lo, hi, feas


# ------------------------------------------------------------------ estimators
def cell_floor_unbiased(pi, s, k):
    pi, s, k = map(lambda x: np.asarray(x, float), (pi, s, k))
    ph = s / k
    return float(np.sum(pi * k / (k - 1) * ph * (1 - ph)))


def pub_floor_corrected(pi, s, k, groups):
    pi, s, k = map(lambda x: np.asarray(x, float), (pi, s, k))
    ph = s / k
    _, idx = groups_index(groups)
    tot = 0.0
    for ii in idx:
        pg = pi[ii].sum()
        if pg <= 0:
            continue
        w = pi[ii] / pg
        mu = float(np.sum(w * ph[ii]))
        V = float(np.sum(w * w * ph[ii] * (1 - ph[ii]) / (k[ii] - 1)))
        tot += pg * (mu * (1 - mu) + V)
    return tot


def pub_floor_plugin(pi, s, k, groups):
    return r_pub(pi, np.asarray(s, float) / np.asarray(k, float), groups)


def clopper_pearson(s, k, alpha):
    lo = 0.0 if s == 0 else stats.beta.ppf(alpha / 2, s, k - s + 1)
    hi = 1.0 if s == k else stats.beta.ppf(1 - alpha / 2, s + 1, k - s)
    return float(lo), float(hi)


def h_range(lo, hi):
    h = lambda x: x * (1 - x)
    vals = [h(lo), h(hi)]
    mx = 0.25 if lo <= 0.5 <= hi else max(vals)
    return min(vals), mx


def boundary_intervals(pi, s, k, groups, alpha=0.05):
    """Simultaneous (Bonferroni over cells) Clopper-Pearson -> conservative bounds for R_cell, R_pub, M."""
    C = len(s)
    a = alpha / C
    cis = [clopper_pearson(int(si), int(ki), a) for si, ki in zip(s, k)]
    pi = np.asarray(pi, float)
    cell_lo = sum(pi[c] * h_range(*cis[c])[0] for c in range(C))
    cell_hi = sum(pi[c] * h_range(*cis[c])[1] for c in range(C))
    _, idx = groups_index(groups)
    pub_lo = pub_hi = 0.0
    for ii in idx:
        pg = pi[ii].sum()
        if pg <= 0:
            continue
        w = pi[ii] / pg
        mlo = float(sum(w[j] * cis[c][0] for j, c in enumerate(ii)))
        mhi = float(sum(w[j] * cis[c][1] for j, c in enumerate(ii)))
        hl, hh = h_range(mlo, mhi)
        pub_lo += pg * hl
        pub_hi += pg * hh
    return dict(alpha=alpha, adjustment=f"Bonferroni over {C} cells", cell_cis=cis, cell_floor=[cell_lo, cell_hi],
                public_floor=[pub_lo, pub_hi], merging_conservative=[pub_lo - cell_hi, pub_hi - cell_lo],
                note="Bounds on p are jointly valid at level 1-alpha; the merging bound is a valid but loose conservative interval.")


def replicates_needed(target=0.05, alpha=0.05, two_sided=False, cells=1):
    """Smallest k such that s=0 of k gives an upper exact bound U with U(1-U) < target."""
    pstar = (1 - math.sqrt(1 - 4 * target)) / 2
    a = alpha / cells
    for k in range(1, 100000):
        U = 1 - (a / 2 if two_sided else a) ** (1 / k)
        if U < pstar:
            return k
    return None


# ------------------------------------------------------------------ hierarchical Bayes (grid) for cells
def hier_beta_binomial(s, k, prior="default", grid=(81, 81), draws=4000, seed=0):
    """p_c ~ Beta(m kappa, (1 - m) kappa), with m ~ Beta(1, 1) and log kappa ~ N(log 4, 1.5^2) (default),
    or a vague alternative (log kappa ~ U[log 0.5, log 200]). Grid posterior over (m, kappa), then
    conjugate draws of p_c. Returns posterior draws for p and summaries."""
    s, k = np.asarray(s, float), np.asarray(k, float)
    ms = np.linspace(0.005, 0.995, grid[0])
    lks = np.linspace(math.log(0.5), math.log(200), grid[1])
    M, LK = np.meshgrid(ms, lks, indexing="ij")
    KA = np.exp(LK)
    a, b = M * KA, (1 - M) * KA
    from scipy.special import betaln

    ll = np.zeros_like(M)
    for si, ki in zip(s, k):
        ll += betaln(a + si, b + ki - si) - betaln(a, b)
    if prior == "default":
        lp = stats.norm.logpdf(LK, math.log(4), 1.5)
    else:
        lp = np.zeros_like(LK)
    post = ll + lp
    post = np.exp(post - post.max())
    post /= post.sum()
    rng = np.random.default_rng(seed)
    flat = rng.choice(post.size, size=draws, p=post.ravel())
    am, bm = a.ravel()[flat], b.ravel()[flat]
    P = np.stack([rng.beta(am + si, bm + ki - si) for si, ki in zip(s, k)], axis=1)
    return P


def bayes_floors(s, k, pi, groups, prior="default", seed=0):
    P = hier_beta_binomial(s, k, prior=prior, seed=seed)
    cells = np.array([r_cell(pi, p) for p in P])
    pubs = np.array([r_pub(pi, p, groups) for p in P])
    q = lambda x: [float(np.percentile(x, 2.5)), float(np.median(x)), float(np.percentile(x, 97.5))]
    # posterior predictive check: replicated successes per cell vs observed
    rng = np.random.default_rng(seed + 1)
    rep = rng.binomial(np.asarray(k, int), P)
    ppp = [float(np.mean(rep[:, c] >= s[c])) for c in range(len(s))]
    return dict(prior=prior, cell_floor=q(cells), public_floor=q(pubs), merging=q(pubs - cells),
                posterior_cell_means=P.mean(0).tolist(), posterior_predictive_p_ge_observed=ppp,
                note="credible intervals (Bayesian), not frequentist confidence intervals")


# ------------------------------------------------------------------ simulations (WP7 12.11)
def simulate(scenario, B=2000, seed=0):
    rng = np.random.default_rng(seed)
    t0 = time.time()
    sc = SCENARIOS[scenario]
    p, k, pi, groups = (np.asarray(sc["p"], float), np.asarray(sc["k"], int), np.asarray(sc["pi"], float), sc["groups"])
    pi = pi / pi.sum()
    true_cell, true_pub = r_cell(pi, p), r_pub(pi, p, groups)
    est = {"cell_unbiased": [], "pub_corrected": [], "pub_plugin": [], "merging_corrected": []}
    cov_cell = cov_pub = 0
    wid_cell = wid_pub = 0.0
    for _ in range(B):
        if sc.get("dependent"):
            # replicates within a cell share a latent draw (assumption-failure negative control)
            s = np.array([rng.binomial(kc, rng.beta(max(pc, 1e-3) * 2, max(1 - pc, 1e-3) * 2)) for pc, kc in zip(p, k)])
        else:
            s = rng.binomial(k, p)
        c = cell_floor_unbiased(pi, s, k)
        pu = pub_floor_corrected(pi, s, k, groups)
        est["cell_unbiased"].append(c)
        est["pub_corrected"].append(pu)
        est["pub_plugin"].append(pub_floor_plugin(pi, s, k, groups))
        est["merging_corrected"].append(pu - c)
        bi = boundary_intervals(pi, s, k, groups)
        cov_cell += bi["cell_floor"][0] <= true_cell <= bi["cell_floor"][1]
        cov_pub += bi["public_floor"][0] <= true_pub <= bi["public_floor"][1]
        wid_cell += bi["cell_floor"][1] - bi["cell_floor"][0]
        wid_pub += bi["public_floor"][1] - bi["public_floor"][0]
    truth = dict(cell_unbiased=true_cell, pub_corrected=true_pub, pub_plugin=true_pub, merging_corrected=true_pub - true_cell)
    rows = []
    for name, v in est.items():
        v = np.asarray(v)
        rows.append(dict(scenario=scenario, estimator=name, truth=truth[name], bias=float(v.mean() - truth[name]),
                         mc_se_bias=float(v.std(ddof=1) / math.sqrt(B)), rmse=float(np.sqrt(np.mean((v - truth[name]) ** 2))),
                         negative_estimates=int(np.sum(v < 0))))
    rows.append(dict(scenario=scenario, estimator="CP-Bonferroni interval (cell floor)", truth=true_cell,
                     coverage=cov_cell / B, mc_se_coverage=math.sqrt(max(cov_cell / B * (1 - cov_cell / B), 1e-12) / B),
                     interval_width=wid_cell / B))
    rows.append(dict(scenario=scenario, estimator="CP-Bonferroni interval (public floor)", truth=true_pub,
                     coverage=cov_pub / B, mc_se_coverage=math.sqrt(max(cov_pub / B * (1 - cov_pub / B), 1e-12) / B),
                     interval_width=wid_pub / B))
    for r in rows:
        r["seconds"] = time.time() - t0
        r["replications"] = B
    return rows


SCENARIOS = {
    "equal_weight_independent": dict(p=[.2, .5, .7, .3], k=[8, 8, 8, 8], pi=[1, 1, 1, 1], groups=["a", "a", "b", "b"]),
    "unequal_replicates": dict(p=[.2, .5, .7, .3], k=[4, 12, 6, 20], pi=[1, 1, 1, 1], groups=["a", "a", "b", "b"]),
    "unequal_declared_weights": dict(p=[.2, .5, .7, .3], k=[8, 8, 8, 8], pi=[.5, .1, .3, .1], groups=["a", "a", "b", "b"]),
    "saturated_cells": dict(p=[0.0, 1.0, 0.0, 1.0], k=[8, 8, 8, 8], pi=[1, 1, 1, 1], groups=["a", "a", "b", "b"]),
    "rare_outcomes": dict(p=[.02, .05, .01, .03], k=[20, 20, 20, 20], pi=[1, 1, 1, 1], groups=["a", "a", "b", "b"]),
    "indistinguishable_groups": dict(p=[0.0, 1.0, 0.1, 0.9], k=[15, 15, 15, 15], pi=[1, 1, 1, 1], groups=["g", "g", "g", "g"]),
    "dependent_replicates": dict(p=[.2, .5, .7, .3], k=[8, 8, 8, 8], pi=[1, 1, 1, 1], groups=["a", "a", "b", "b"], dependent=True),
    "empty_weight_group": dict(p=[.2, .5, .7, .3], k=[8, 8, 8, 8], pi=[1, 1, 0, 0], groups=["a", "a", "b", "b"]),
}
