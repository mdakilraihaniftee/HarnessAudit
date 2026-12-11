"""Frozen forecast shrinkage and reference intervals for known verification designs."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from scipy.stats import beta, hypergeom

from .verification import augmented


def _probabilities(*values):
    for value in values:
        array = np.asarray(value, dtype=float)
        if not np.isfinite(array).all() or np.any((array < 0) | (array > 1)):
            raise ValueError("forecasts and outcomes must be finite and in [0,1]")


def coefficient(y, baseline, forecast, *, pi=None, bounds=(0.0, 1.0), ridge=0.0):
    """Calibrate on a separate pool. With pi=None use the SRS centered objective."""
    _probabilities(y, baseline, forecast)
    y, baseline, forecast = (np.asarray(x, dtype=float) for x in (y, baseline, forecast))
    if y.ndim == 0 or y.shape[-1] < 2 or not np.isfinite(ridge) or ridge < 0:
        raise ValueError("calibration requires at least two observations and nonnegative ridge")
    if bounds is not None and (
        len(bounds) != 2 or bounds[0] > 0 or bounds[1] < 0 or not np.isfinite(bounds).all()
    ):
        raise ValueError("bounds must contain the reference coefficient zero")
    d, residual = forecast - baseline, y - baseline
    if pi is None:
        d = d - d.mean(axis=-1, keepdims=True)
        residual = residual - residual.mean(axis=-1, keepdims=True)
        weight = 1
    else:
        _probabilities(pi)
        pi = np.asarray(pi)
        if np.any(pi <= 0):
            raise ValueError("verification probability must be positive")
        weight = (1 - pi) / pi
    denominator = np.mean(weight * d**2, axis=-1)
    numerator = np.mean(weight * d * residual, axis=-1)
    result = np.divide(
        numerator, denominator + ridge, out=np.zeros_like(denominator), where=denominator > 0
    )
    return np.clip(result, *bounds) if bounds is not None else result


def generalized_difference(pool_forecast, sample_indices, sampled_y):
    """Fixed-size SRS estimator and its design-variance estimate."""
    _probabilities(sampled_y)
    predictors = np.asarray(pool_forecast, dtype=float)
    indexes = np.asarray(sample_indices)
    y = np.asarray(sampled_y)
    if predictors.ndim != 1 or indexes.ndim != 1 or y.shape != indexes.shape:
        raise ValueError("expected one weighted outcome per sampled trajectory")
    total, count = len(predictors), len(indexes)
    if (
        not 1 <= count <= total
        or indexes.dtype.kind not in "iu"
        or len(set(indexes)) != count
        or np.any((indexes < 0) | (indexes >= total))
        or not np.isfinite(predictors).all()
    ):
        raise ValueError("invalid fixed-size sampling design")
    residual = y - predictors[indexes]
    variance = (
        0.0
        if count == total
        else (float((1 - count / total) * residual.var(ddof=1) / count) if count > 1 else None)
    )
    return float(predictors.mean() + residual.mean()), variance


def stratified_difference(strata):
    """Combine independently sampled strata by their population weights."""
    total = sum(len(pool) for pool, _, _ in strata)
    if not total:
        raise ValueError("at least one eligible stratum is required")
    point, variance = 0.0, 0.0
    for pool, indices, outcomes in strata:
        estimate, var = generalized_difference(pool, indices, outcomes)
        weight = len(pool) / total
        point += weight * estimate
        variance = None if variance is None or var is None else variance + weight**2 * var
    return point, variance


def clopper_pearson(k, n, alpha=0.05):
    if not 0 < alpha < 1 or np.any((np.asarray(k) < 0) | (np.asarray(k) > n)) or n < 1:
        raise ValueError("invalid binomial sample")
    k = np.asarray(k)
    return np.where(k == 0, 0.0, beta.ppf(alpha / 2, k, n - k + 1)), np.where(
        k == n, 1.0, beta.ppf(1 - alpha / 2, k + 1, n - k)
    )


@lru_cache
def hypergeometric_interval(k: int, n: int, population: int, alpha=0.05):
    """Equal-tailed inversion on the finite number of positives."""
    if not 0 <= k <= n <= population or n < 1 or not 0 < alpha < 1:
        raise ValueError("invalid hypergeometric sample")
    totals = np.arange(k, population - n + k + 1)
    included = totals[
        (hypergeom.sf(k - 1, population, totals, n) >= alpha / 2)
        & (hypergeom.cdf(k, population, totals, n) >= alpha / 2)
    ]
    return included[0] / population, included[-1] / population


def contrast_outer(control, treatment):
    return max(-1.0, treatment[0] - control[1]), min(1.0, treatment[1] - control[0])


def conservative_srs_selection(
    y, baseline, candidate, *, alpha=0.05, min_gain=0.005, comparisons=1
):
    """Independent paired validation of residual-variance gain for bounded forecasts."""
    _probabilities(y, baseline, candidate)
    if not 0 < alpha < 1 or comparisons < 1 or min_gain < 0:
        raise ValueError("invalid validation rule")
    y, baseline, candidate = (np.asarray(x) for x in (y, baseline, candidate))
    n_pairs = y.shape[-1] // 2
    if not n_pairs:
        raise ValueError("at least one independent pair is required")

    def differences(forecast):
        residual = (y - forecast)[..., : 2 * n_pairs]
        return residual[..., ::2] - residual[..., 1::2]

    gain = np.mean((differences(baseline) ** 2 - differences(candidate) ** 2) / 2, axis=-1)
    # Each gain is in [-2,2]. Distinct i.i.d. pairs make Hoeffding applicable.
    lower = gain - 4 * np.sqrt(np.log(comparisons / alpha) / (2 * n_pairs))
    return gain, lower, lower > min_gain


def bernoulli_correction(prediction, sampled_y, sampled, pi):
    _probabilities(prediction, pi)
    _probabilities(np.asarray(sampled_y)[np.asarray(sampled, dtype=bool)])
    if np.any(np.asarray(pi) <= 0):
        raise ValueError("verification probability must be positive")
    return augmented(prediction, sampled_y, sampled, pi)
