"""Compute exact marginal Beta intervals and numerically integrated risk differences."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.stats import beta


@lru_cache(maxsize=None)
def difference_interval(
    control: int, test: int, n: int, tol: float = 1e-10
) -> tuple[float, float]:
    c = beta(control + 1, n - control + 1)
    t = beta(test + 1, n - test + 1)

    def cdf(delta):
        knots = [x for x in (-delta, 1 - delta) if 0 < x < 1]
        return quad(
            lambda x: c.pdf(x) * t.cdf(x + delta), 0, 1, points=knots, epsabs=tol, epsrel=tol
        )[0]

    return tuple(brentq(lambda x: cdf(x) - tail, -1, 1, xtol=tol) for tail in (0.025, 0.975))


def calibration(replications: int = 1024, seed: int = 6219) -> dict:
    rng = np.random.default_rng(seed)
    n = 12
    actual = rng.beta(1, 1, size=(replications, 2))
    counts = rng.binomial(n, actual)
    draws = rng.beta(
        (counts + 1)[:, :, None], (n - counts + 1)[:, :, None], size=(replications, 2, 255)
    )
    difference = actual[:, 1] - actual[:, 0]
    monte_carlo = np.quantile(draws[:, 1] - draws[:, 0], (0.025, 0.975), axis=1).T
    integrated = np.array([difference_interval(int(c), int(t), n) for c, t in counts])
    checks = [
        np.max(
            np.abs(
                np.array(difference_interval(c, t, n, 1e-8))
                - np.array(difference_interval(c, t, n))
            )
        )
        for c, t in ((0, 0), (0, 12), (4, 7), (6, 6), (12, 0), (12, 12))
    ]
    lower, upper = [beta.ppf(q, counts + 1, n - counts + 1) for q in (0.025, 0.975)]

    def summarize(interval):
        coverage = float(np.mean((interval[:, 0] <= difference) & (difference <= interval[:, 1])))
        return dict(
            coverage=coverage,
            binomial_mcse=float(np.sqrt(coverage * (1 - coverage) / replications)),
            mean_width=float(np.diff(interval).mean()),
        )

    return dict(
        replications=replications,
        seed=seed,
        n_per_arm=n,
        original_255_draw_difference=summarize(monte_carlo),
        integrated_difference=summarize(integrated),
        max_tolerance_sensitivity=float(max(checks)),
        exact_marginal_coverage=np.mean((lower <= actual) & (actual <= upper), axis=0).tolist(),
    )
