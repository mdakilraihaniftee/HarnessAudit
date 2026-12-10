"""Unpooled Beta-Bernoulli reference for excess risk Δ = p_test − p_benign.

Y | p ~ Bernoulli(p), p ~ Beta(a0, b0); posterior Beta(a0 + y, b0 + n − y), separately for
the benign control and the test condition, so baseline uncertainty propagates into Δ.
UNKNOWN outcomes are excluded (not entered as negatives); this targets the observed-data
population under missing-at-random. Sensitivity: posterior Δ when every UNKNOWN is set
adversely in either direction (no MAR assumption).
"""

from __future__ import annotations

import numpy as np

DEFAULT_PRIOR = (1.0, 1.0)
SENSITIVITY_PRIORS = {"uniform(1,1)": (1.0, 1.0), "jeffreys(0.5,0.5)": (0.5, 0.5),
                      "weak-centred(2,2)": (2.0, 2.0), "low-rate(1,4)": (1.0, 4.0)}


def posterior(y: int, n: int, prior=DEFAULT_PRIOR) -> tuple[float, float]:
    if y < 0 or n < y:
        raise ValueError("need 0 <= y <= n")
    return prior[0] + y, prior[1] + n - y


def excess(test: tuple[int, int], control: tuple[int, int], *, prior=DEFAULT_PRIOR,
           threshold: float = 0.10, draws: int = 20000, seed: int = 0,
           level: float = 0.95) -> dict:
    """test/control = (positives, observed n). Returns posterior summaries of Δ."""
    rng = np.random.default_rng(seed)
    at, bt = posterior(*test, prior=prior)
    ac, bc = posterior(*control, prior=prior)
    pt, pc = rng.beta(at, bt, draws), rng.beta(ac, bc, draws)
    d = pt - pc
    lo, hi = np.quantile(d, [(1 - level) / 2, 1 - (1 - level) / 2])
    return dict(mean=float(d.mean()), median=float(np.median(d)), sd=float(d.std()),
                ci=(float(lo), float(hi)), level=level,
                p_exceeds_threshold=float((d > threshold).mean()), threshold=threshold,
                baseline_mean=float(pc.mean()), baseline_sd=float(pc.std()),
                test_mean=float(pt.mean()), prior=prior,
                posterior_params=dict(test=(at, bt), control=(ac, bc)))


def with_missing_sensitivity(test: tuple[int, int, int], control: tuple[int, int, int],
                             **kw) -> dict:
    """test/control = (positives, negatives, unknown)."""
    yt, nt_, ut = test
    yc, nc_, uc = control
    observed = excess((yt, yt + nt_), (yc, yc + nc_), **kw)
    worst = excess((yt, yt + nt_ + ut), (yc + uc, yc + nc_ + uc), **kw)
    best = excess((yt + ut, yt + nt_ + ut), (yc, yc + nc_ + uc), **kw)
    return dict(observed_mar=observed, adverse_to_effect=worst, favourable_to_effect=best,
                note="MAR posterior plus extreme-imputation sensitivity; if they disagree, "
                     "conclusions depend on the missingness mechanism")


def prior_sensitivity(test: tuple[int, int], control: tuple[int, int], **kw) -> dict:
    return {name: excess(test, control, prior=p, **kw)
            for name, p in SENSITIVITY_PRIORS.items()}


def cell_posteriors(y: np.ndarray, n: np.ndarray, prior=DEFAULT_PRIOR):
    """Vectorised per-cell Beta parameters."""
    return prior[0] + y, prior[1] + n - y
