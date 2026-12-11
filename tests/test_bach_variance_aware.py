"""Design and interval regressions for the variance-aware BACH study."""

from itertools import combinations

import numpy as np
import pytest
from scipy.stats import hypergeom

from multi_agent.research_bach.variance_aware import (
    bernoulli_correction,
    clopper_pearson,
    coefficient,
    conservative_srs_selection,
    generalized_difference,
    hypergeometric_interval,
    stratified_difference,
)


def test_coefficient_respects_design_objective_and_reference_fallback():
    y = [0, 0, 1, 1]
    assert coefficient(y, 0.5, [0, 0, 1, 1]) == pytest.approx(1)
    assert coefficient(y, 0.5, [1, 1, 0, 0]) == 0
    assert coefficient(y, 0.5, [1, 1, 0, 0], bounds=None) == pytest.approx(-1)
    assert coefficient(y, 0.5, [0.5] * 4) == 0
    assert coefficient(y, 0.5, [0, 0, 1, 1], pi=[1] * 4) == 0
    assert coefficient(y, 0.5, [0, 0, 1, 1], ridge=0.25) == pytest.approx(0.5)
    assert coefficient(y, 0.5, [1, 0, 1, 1], pi=[1, 0.2, 0.8, 0.55]) == pytest.approx(1)


def test_fixed_size_expectation_and_variance_by_enumeration():
    truth = np.array([0, 1, 1, 0, 1])
    forecast = np.array([0.1, 0.8, 0.2, 0.6, 0.3])
    estimates = [
        generalized_difference(forecast, list(s), truth[list(s)])
        for s in combinations(range(5), 2)
    ]
    points, variance = zip(*estimates, strict=True)
    assert np.mean(points) == pytest.approx(truth.mean())
    assert np.mean(variance) == pytest.approx(np.var(points))
    census, census_variance = generalized_difference(forecast, [0, 1, 2, 3, 4], truth)
    assert census == pytest.approx(truth.mean())
    assert census_variance == 0
    with pytest.raises(ValueError):
        generalized_difference(forecast, [1, 1], [0, 0])


def test_stratified_estimate_keeps_population_weights():
    strata = [([0.5, 0.5], [0], [0]), ([0.5] * 4, [1, 2], [1, 1])]
    result, variance = stratified_difference(strata)
    assert result == pytest.approx(2 / 3)
    assert variance is None


def test_finite_interval_coverage_includes_boundaries():
    n, population = 7, 18
    for true_positives in range(population + 1):
        coverage = sum(
            hypergeom.pmf(k, population, true_positives, n)
            for k in range(n + 1)
            if hypergeometric_interval(k, n, population)[0]
            <= true_positives / population
            <= hypergeometric_interval(k, n, population)[1]
        )
        assert coverage >= 0.95 - 1e-12
    assert hypergeometric_interval(0, population, population) == (0, 0)
    assert hypergeometric_interval(population, population, population) == (1, 1)
    assert clopper_pearson(0, 120)[0] == 0
    assert clopper_pearson(120, 120)[1] == 1


def test_bernoulli_correction_has_design_expectation_and_keeps_unsampled_unknown():
    selected = np.array([False, True])
    p = 0.25
    observed = np.array([np.nan, 1.0])
    corrected = bernoulli_correction(0.3, observed, selected, p)
    assert corrected @ [0.75, 0.25] == pytest.approx(1)
    with pytest.raises(ValueError):
        bernoulli_correction(0.3, observed, selected, 0)


def test_conservative_guard_requires_independent_pair_evidence():
    scarce = [0, 1] * 64
    assert not conservative_srs_selection(scarce, 0.5, scarce)[2]
    y = [0, 1] * 256
    gain, lower, selected = conservative_srs_selection(y, 0.5, y)
    assert gain == pytest.approx(0.5)
    assert lower > 0.005
    assert selected
    gain, lower, selected = conservative_srs_selection(y, 0.5, 0.5)
    assert gain == 0
    assert lower < 0
    assert not selected
