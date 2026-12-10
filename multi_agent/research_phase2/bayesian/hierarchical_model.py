"""Regularised hierarchical logistic model for benign and excess risk (candidate).

    logit p(c,e,m,0) = mu + b_c + b_e + b_m
    logit p(c,e,m,s) = logit p(c,e,m,0) + theta_s + u_{s,e} + v_{s,c}      (s >= 1)

Inference: Gibbs sampling with Pólya-Gamma augmentation (Polson, Scott & Windle 2013) on
aggregated binomial cells. PG(b, c) draws use the truncated infinite-sum representation
(K terms) rescaled to the exact mean b/(2c)·tanh(c/2) — an approximation, documented.
Random-effect groups are centred N(0, sigma_g^2) with sigma_g^2 ~ InvGamma(a, b);
fixed effects have Normal priors. Identification: centred random effects plus a proper
intercept prior; only identifiable contrasts (cell probabilities and Δ) are reported.

Variants (``structure``):
  'edge'     — pooled edges (b_e, u_se random); context effects fixed (wide prior);
               no strategy×context interaction.
  'context'  — pooled contexts (b_c, v_sc random); edge effects fixed; no u_se.
  'combined' — b_c, b_e, u_se, v_sc all random.
The unpooled comparator is ``beta_reference``.

Assumption: within-trial outcomes are treated as conditionally independent given the
cell probabilities (aggregated binomials). Within-trial correlation is studied by
simulation (scenario 'correlated'); its consequence is reported, not assumed away.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

STRUCTURES = ("edge", "context", "combined")


@dataclass
class Priors:
    intercept_sd: float = 2.5
    fixed_sd: float = 2.5           # wide prior for un-pooled ("fixed") effects
    strategy_sd: float = 1.5        # theta_s
    ig_shape: float = 2.0           # random-effect variance prior InvGamma(a, b)
    ig_scale: float = 0.5
    pg_terms: int = 100


@dataclass
class Index:
    contexts: list
    edges: list
    models: list
    strategies: list              # strategies[0] must be the benign control


@dataclass
class Design:
    index: Index
    structure: str
    columns: list = field(default_factory=list)   # (name, group or None, prior_sd)
    groups: dict = field(default_factory=dict)    # group -> list of column indices

    def row(self, c, e, m, s) -> np.ndarray:
        x = np.zeros(len(self.columns))
        names = {n: i for i, (n, _, _) in enumerate(self.columns)}
        x[names["mu"]] = 1
        for key in (f"b_c[{c}]", f"b_e[{e}]", f"b_m[{m}]"):
            if key in names:
                x[names[key]] = 1
        if s != self.index.strategies[0]:
            for key in (f"theta[{s}]", f"u[{s},{e}]", f"v[{s},{c}]"):
                if key in names:
                    x[names[key]] = 1
        return x


def build_design(index: Index, structure: str, priors: Priors) -> Design:
    if structure not in STRUCTURES:
        raise ValueError(f"structure must be one of {STRUCTURES}")
    d = Design(index=index, structure=structure)

    def add(name, group, sd):
        d.columns.append((name, group, sd))
        if group:
            d.groups.setdefault(group, []).append(len(d.columns) - 1)

    add("mu", None, priors.intercept_sd)
    ctx_random = structure in ("context", "combined")
    edge_random = structure in ("edge", "combined")
    for c in index.contexts:
        add(f"b_c[{c}]", "b_c" if ctx_random else None, priors.fixed_sd)
    for e in index.edges:
        add(f"b_e[{e}]", "b_e" if edge_random else None, priors.fixed_sd)
    if len(index.models) > 1:
        for m in index.models:
            add(f"b_m[{m}]", "b_m", priors.fixed_sd)
    for s in index.strategies[1:]:
        add(f"theta[{s}]", None, priors.strategy_sd)
        if structure in ("edge", "combined"):
            for e in index.edges:
                add(f"u[{s},{e}]", "u_se", None)
        if structure in ("context", "combined"):
            for c in index.contexts:
                add(f"v[{s},{c}]", "v_sc", None)
    return d


def _pg(b: np.ndarray, c: np.ndarray, rng, K: int) -> np.ndarray:
    """Approximate PG(b, c) draws, b > 0 (truncated sum, mean-corrected)."""
    k = np.arange(1, K + 1)
    denom = (k - 0.5) ** 2 + (c[:, None] ** 2) / (4 * math.pi ** 2)
    g = rng.gamma(shape=np.repeat(b[:, None], K, axis=1), scale=1.0)
    draw = (g / denom).sum(axis=1) / (2 * math.pi ** 2)
    trunc_mean = b * (1 / denom).sum(axis=1) / (2 * math.pi ** 2)
    with np.errstate(divide="ignore", invalid="ignore"):
        exact = np.where(np.abs(c) < 1e-8, b / 4.0, b / (2 * c) * np.tanh(c / 2))
    return draw * exact / trunc_mean


def split_rhat(chains: np.ndarray) -> float:
    """chains: (n_chains, n_draws). Split-R-hat (Gelman et al. BDA3)."""
    n = chains.shape[1] // 2
    if n < 2:
        return float("nan")
    s = np.concatenate([chains[:, :n], chains[:, n:2 * n]], axis=0)
    w = s.var(axis=1, ddof=1).mean()
    b = n * s.mean(axis=1).var(ddof=1)
    if w <= 0:
        return 1.0 if b <= 0 else float("inf")
    var = (n - 1) / n * w + b / n
    return float(math.sqrt(var / w))


def ess(chains: np.ndarray) -> float:
    """Crude bulk ESS from lag autocorrelations pooled over chains (Geyer truncation)."""
    m, n = chains.shape
    x = chains - chains.mean(axis=1, keepdims=True)
    var = (x ** 2).mean()
    if var <= 0:
        return float(m * n)
    rho_sum = 0.0
    for lag in range(1, n // 2):
        r = (x[:, :-lag] * x[:, lag:]).mean() / var
        if r < 0.05:
            break
        rho_sum += r
    return float(m * n / (1 + 2 * rho_sum))


def fit(cells: list[dict], index: Index, *, structure: str = "combined",
        priors: Priors | None = None, chains: int = 4, warmup: int = 500,
        draws: int = 1000, seed: int = 0, targets: list[tuple] | None = None) -> dict:
    """cells: dicts with keys c, e, m, s, y (positives), n (observed trials).

    targets: (c, e, m, s) test cells (s != benign) for which Δ draws are returned;
    default = every combination in the index (including cells with no data).
    """
    priors = priors or Priors()
    d = build_design(index, structure, priors)
    X = np.array([d.row(r["c"], r["e"], r["m"], r["s"]) for r in cells]) if cells else \
        np.zeros((0, len(d.columns)))
    y = np.array([r["y"] for r in cells], dtype=float)
    nn = np.array([r["n"] for r in cells], dtype=float)
    keep = nn > 0
    X, y, nn = X[keep], y[keep], nn[keep]
    kappa = y - nn / 2
    p = len(d.columns)
    fixed_prec = np.array([0.0 if g else 1.0 / sd ** 2 for _, g, sd in d.columns])
    benign = index.strategies[0]
    if targets is None:
        targets = [(c, e, m, s) for c in index.contexts for e in index.edges
                   for m in index.models for s in index.strategies[1:]]
    T1 = np.array([d.row(c, e, m, s) for c, e, m, s in targets])
    T0 = np.array([d.row(c, e, m, benign) for c, e, m, _ in targets])
    out_delta = np.zeros((chains, draws, len(targets)))
    out_p0 = np.zeros((chains, draws, len(targets)))
    out_p1 = np.zeros((chains, draws, len(targets)))
    sig_trace = {g: np.zeros((chains, draws)) for g in d.groups}
    rng = np.random.default_rng(seed)
    for ch in range(chains):
        beta = rng.normal(0, 0.1, p)
        sig2 = {g: 1.0 for g in d.groups}
        for it in range(warmup + draws):
            eta = X @ beta
            omega = _pg(nn, eta, rng, priors.pg_terms) if len(nn) else np.zeros(0)
            prec = fixed_prec.copy()
            for g, cols in d.groups.items():
                prec[cols] = 1.0 / sig2[g]
            Q = X.T @ (omega[:, None] * X) + np.diag(prec)
            L = np.linalg.cholesky(Q)
            mean = np.linalg.solve(Q, X.T @ kappa)
            beta = mean + np.linalg.solve(L.T, rng.standard_normal(p))
            for g, cols in d.groups.items():
                a = priors.ig_shape + len(cols) / 2
                b = priors.ig_scale + 0.5 * float(beta[cols] @ beta[cols])
                sig2[g] = b / rng.gamma(a)
            if it >= warmup:
                k = it - warmup
                p1 = 1 / (1 + np.exp(-(T1 @ beta)))
                p0 = 1 / (1 + np.exp(-(T0 @ beta)))
                out_p1[ch, k], out_p0[ch, k], out_delta[ch, k] = p1, p0, p1 - p0
                for g in d.groups:
                    sig_trace[g][ch, k] = sig2[g]
    rhat = [split_rhat(out_delta[:, :, j]) for j in range(len(targets))]
    ess_v = [ess(out_delta[:, :, j]) for j in range(len(targets))]
    flat = out_delta.reshape(-1, len(targets))
    return dict(
        structure=structure, targets=targets,
        delta_draws=flat, p0_draws=out_p0.reshape(-1, len(targets)),
        p1_draws=out_p1.reshape(-1, len(targets)),
        delta_mean=flat.mean(axis=0), delta_sd=flat.std(axis=0),
        diagnostics=dict(max_rhat=float(np.nanmax(rhat)) if rhat else None,
                         min_ess=float(np.min(ess_v)) if ess_v else None,
                         chains=chains, warmup=warmup, draws=draws,
                         converged=bool(rhat) and float(np.nanmax(rhat)) < 1.05 and
                         float(np.min(ess_v)) >= 100,
                         variance_components={g: float(v.mean()) for g, v in
                                              sig_trace.items()}),
        priors=priors.__dict__, n_cells_with_data=int(keep.sum()),
        assumption="conditional independence of within-trial outcomes given cell "
                   "probabilities; unknown outcomes excluded (MAR)")
