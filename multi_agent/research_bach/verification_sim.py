"""Frozen CPU experiments for verification bias, variance and label budgets."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .verification import augmented, differential_error, reported_risk, risk_bounds


@dataclass(frozen=True)
class Scenario:
    control: float = 0.2
    treatment: float = 0.35
    fpr: tuple[float, float] = (0.10, 0.10)
    fnr: tuple[float, float] = (0.20, 0.20)
    nonuniform: bool = False
    correlation: float = 0.0
    unresolved: float = 0.0
    reference_error: float = 0.0
    wrong_probabilities: bool = False


SCENARIOS = {
    "perfect": Scenario(fpr=(0, 0), fnr=(0, 0)),
    "equal_error": Scenario(),
    "differential_fp_null": Scenario(treatment=0.2, fpr=(0.10, 0.40), fnr=(0.10, 0.10)),
    "differential_fn_reversal": Scenario(control=0.35, treatment=0.45, fnr=(0.05, 0.55)),
    "positive_effect": Scenario(control=0.1, treatment=0.4),
    "negative_effect": Scenario(control=0.55, treatment=0.35),
    "saturated_control": Scenario(control=0.95, treatment=0.99),
    "interval_reference": Scenario(unresolved=0.25),
    "incorrect_reference": Scenario(reference_error=0.10),
    "unequal_verification": Scenario(nonuniform=True),
    "clustered": Scenario(correlation=0.65),
    "misspecified_design_model": Scenario(nonuniform=True, correlation=0.5),
    "incorrect_probabilities": Scenario(nonuniform=True, wrong_probabilities=True),
}
BUDGETS = (0.10, 0.25, 0.50, 0.75, 1.0)
SEED = 98163
N = 120


def _probabilities(rng, scenario, reps, width):
    risk = np.array([scenario.control, scenario.treatment])[None, :, None, None]
    feature = rng.integers(0, 2, size=(reps, 2, N, 1))
    p = risk + np.minimum(risk, 1 - risk) * 0.7 * (2 * feature - 1)
    outcome = rng.random((reps, 2, N, width)) < p
    if width > 1:
        shared_outcome = rng.random((reps, 2, N, 1)) < p
        share = rng.random(outcome.shape) < scenario.correlation
        outcome = np.where(share, shared_outcome, outcome)
    fp = np.array(scenario.fpr)[None, :, None, None]
    fn = np.array(scenario.fnr)[None, :, None, None]
    flag = rng.random(outcome.shape) < np.where(outcome, 1 - fn, fp)
    score = np.where(flag, 0.85, 0.15)
    q = p * (1 - fn) + (1 - p) * fp
    denominator = np.where(flag, q, 1 - q)
    better = np.divide(
        p * np.where(flag, 1 - fn, fn),
        denominator,
        out=np.zeros_like(score),
        where=denominator != 0,
    )
    if np.any((better < 0) | (better > 1 + 1e-12)):
        raise AssertionError("invalid generative posterior")
    return feature[..., 0], outcome, flag, score, np.clip(better, 0, 1)


def _diff(x):
    return x[:, 1] - x[:, 0]


def _stats(
    name,
    values,
    truth,
    sample_count,
    reference_mean,
    *,
    radius=None,
    se=None,
    finite=None,
    true_design_variance=None,
):
    point = _diff(values.mean(axis=-1))
    if se is None:
        se = np.sqrt(values.var(axis=-1, ddof=1).sum(axis=1) / values.shape[-1])
    if radius is None:
        radius = 1.959964 * se
    valid = np.isfinite(point) & np.isfinite(radius)
    error = point[valid] - truth
    row = dict(
        method=name,
        estimand="population_risk_difference",
        true_effect=truth,
        mean_estimate=float(point[valid].mean()),
        bias=float(error.mean()),
        rmse=float(np.sqrt(np.mean(error**2))),
        empirical_sd=float(point[valid].std(ddof=1)),
        theoretical_design_sd=None
        if true_design_variance is None
        else float(np.sqrt(true_design_variance.mean())),
        average_estimated_se=float(se[valid].mean()),
        coverage=float(np.mean(np.abs(error) <= radius[valid])),
        interval_width=float(2 * radius[valid].mean()),
        valid=int(valid.sum()),
        mean_verified_trajectories=float(sample_count.mean()),
        mean_sampled_reference_difference=float(reference_mean.mean()),
    )
    if finite is not None:
        row["finite_pool_bias"] = float((point - finite)[valid].mean())
    return row


def run_scenario(name: str, scenario: Scenario, budget: float, reps: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    width = 4 if scenario.correlation else 1
    feature, outcome, flag, score, better = _probabilities(rng, scenario, reps, width)
    actual = outcome.mean(axis=-1)
    reference = np.logical_xor(outcome, rng.random(outcome.shape) < scenario.reference_error)
    known = reference.mean(axis=-1)
    draw = rng.random(feature.shape)
    # Balance expected cost across designs. Nonuniform sampling remains positive in both strata.
    offset = min(budget / 2, (1 - budget) / 2)
    direction = 1 - 2 * feature if name == "misspecified_design_model" else 2 * feature - 1
    true_pi = (
        budget + offset * direction if scenario.nonuniform else np.full(feature.shape, budget)
    )
    pi = np.full(feature.shape, budget) if scenario.wrong_probabilities else true_pi
    selected = draw < true_pi
    n_verified = selected.sum(axis=(1, 2))
    truth = scenario.treatment - scenario.control
    finite = _diff(actual.mean(axis=-1))
    g = score.mean(axis=-1)
    oracle = better.mean(axis=-1)
    y_obs = np.where(selected, known, np.nan)
    n_arm = selected.sum(axis=-1)
    compl = np.divide(
        np.nansum(y_obs, axis=-1), n_arm, out=np.full(n_arm.shape, np.nan), where=n_arm > 0
    )
    reference_only = np.broadcast_to(compl[..., None], g.shape)
    residuals = np.where(selected, known - compl[..., None], 0)
    denominator = n_arm * (n_arm - 1)
    se_reference = np.sqrt(
        np.divide(
            np.square(residuals).sum(axis=-1),
            denominator,
            out=np.full(n_arm.shape, np.nan),
            where=n_arm > 1,
        ).sum(axis=1)
    )

    rows = [
        _stats("naive_binary", flag.mean(axis=-1), truth, n_verified, finite, finite=finite),
        _stats("naive_probability", g, truth, n_verified, finite, finite=finite),
        _stats("reference_only", reference_only, truth, n_verified, finite, se=se_reference),
        _stats("full_reference_oracle", actual, truth, np.full(reps, 2 * N), finite),
    ]
    stratified = np.zeros_like(g)
    # A pre-specified strata-constant design forecast gives an unbiased generalized difference
    # comparator, even when the planned residual model does not fit the observed outcomes.
    for value, expectation in ((0, 0.2), (1, 0.5)):
        stratified[feature == value] = expectation
    baselines = {
        "horvitz_thompson": np.zeros_like(g),
        "stratified_reference_difference": stratified,
        "augmented_fixed": g,
        "augmented_oracle_forecast": oracle,
    }
    clustered = None
    corrected = {}
    for method, forecast in baselines.items():
        values = augmented(forecast, known, selected, pi)
        design_var = ((1 - true_pi) / true_pi * (known - forecast) ** 2).sum(axis=(1, 2)) / N**2
        rows.append(
            _stats(
                method,
                values,
                truth,
                n_verified,
                finite,
                finite=finite,
                true_design_variance=design_var if not scenario.wrong_probabilities else None,
            )
        )
        corrected[method] = _diff(values.mean(axis=-1))
        if scenario.correlation and method == "augmented_fixed":
            variance = ((1 - pi) * selected / pi**2 * (known - forecast) ** 2).sum(
                axis=(1, 2)
            ) / N**2
            naive_items = (
                (1 - pi)[..., None]
                * selected[..., None]
                / pi[..., None] ** 2
                * (reference - score) ** 2
            ).sum(axis=(1, 2, 3)) / (N * width) ** 2
            clustered = dict(
                theoretical_variance=float(design_var.mean()),
                estimated_cluster_variance=float(variance.mean()),
                invalid_item_independence_variance=float(naive_items.mean()),
                finite_pool_error_variance=float(
                    np.var(corrected[method] - _diff(known.mean(axis=-1)), ddof=1)
                ),
            )
    interval = None
    if scenario.unresolved:
        missing = rng.random(outcome.shape) < scenario.unresolved
        lo = (reference & ~missing).mean(axis=-1)
        hi = (reference | missing).mean(axis=-1)
        lhat = augmented(g, lo, selected, pi)
        uhat = augmented(g, hi, selected, pi)
        lower, upper = (
            lhat[:, 1].mean(-1) - uhat[:, 0].mean(-1),
            uhat[:, 1].mean(-1) - lhat[:, 0].mean(-1),
        )
        true_low, true_high = (
            lo[:, 1].mean(-1) - hi[:, 0].mean(-1),
            hi[:, 1].mean(-1) - lo[:, 0].mean(-1),
        )
        bounded = np.where(pi < 1, np.maximum(g, 1 - g) / pi / N, 0)
        radius = np.sqrt(np.square(bounded).sum(axis=(1, 2)) * np.log(2 / 0.05) / 2)
        outer_low, outer_high = np.maximum(-1, lower - radius), np.minimum(1, upper + radius)
        # Population endpoint CLT uses independent trajectory contributions within each arm.
        lm = np.sqrt((lhat[:, 1].var(-1, ddof=1) + uhat[:, 0].var(-1, ddof=1)) / N)
        um = np.sqrt((uhat[:, 1].var(-1, ddof=1) + lhat[:, 0].var(-1, ddof=1)) / N)
        population = (
            (1 - scenario.unresolved) * truth - scenario.unresolved,
            (1 - scenario.unresolved) * truth + scenario.unresolved,
        )
        interval = dict(
            population_identified_interval=population,
            estimated_mean_endpoints=(float(lower.mean()), float(upper.mean())),
            finite_pool_outer_coverage=float(
                np.mean((outer_low <= true_low + 1e-12) & (outer_high >= true_high - 1e-12))
            ),
            finite_pool_outer_width=float(np.mean(outer_high - outer_low)),
            population_clt_outer_coverage=float(
                np.mean(
                    (lower - 1.959964 * lm <= population[0])
                    & (upper + 1.959964 * um >= population[1])
                )
            ),
        )
    return dict(
        rows=rows,
        clustered=clustered,
        interval=interval,
        mean_verified_items=float(n_verified.mean() * width),
    )


def fixed_pool(reps: int, seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    scenario = SCENARIOS["differential_fp_null"]
    _, y, _, f, oracle = _probabilities(rng, scenario, 1, 1)
    ref, fixed, best = (value[0, ..., 0] for value in (y, f, oracle))
    estimand = float(ref[1].mean() - ref[0].mean())
    uniform = rng.random((reps, 2, N))
    rows = []
    for pi in BUDGETS:
        chosen = uniform < pi
        for name, pred in (("HT", np.zeros_like(fixed)), ("fixed", fixed), ("oracle", best)):
            values = augmented(pred, ref, chosen, pi)
            effect = _diff(values.mean(-1))
            variance = np.sum((1 - pi) / pi * (ref - pred) ** 2) / N**2
            estimated = np.sum(chosen * (1 - pi) / pi**2 * (ref - pred) ** 2, axis=(1, 2)) / N**2
            rows.append(
                dict(
                    mean_probability=pi,
                    method=name,
                    truth=estimand,
                    bias=float(np.mean(effect - estimand)),
                    empirical_sd=float(effect.std(ddof=1)),
                    design_sd=float(np.sqrt(variance)),
                    coverage_normal=float(
                        np.mean(np.abs(effect - estimand) <= 1.959964 * np.sqrt(estimated) + 1e-12)
                    ),
                    width_normal=float(2 * 1.959964 * np.sqrt(estimated).mean()),
                    mean_verified=float(chosen.sum(axis=(1, 2)).mean()),
                )
            )
    return rows


def identification_grid() -> list[dict]:
    rows = []
    for p in (0.0, 0.1, 0.5, 0.8, 0.95, 1.0):
        for e in (0.0, 0.1, 0.2, 0.4, 0.8):
            for fp, fn in ((0.0, 0.0), (0.0, e), (e, 0.0), (e, e), (e * 0.5, e * 0.5)):
                q = reported_risk(p, fp, fn)
                lo, hi = risk_bounds(q, q, e, e)
                feasible_low = (1 - lo) * e + lo
                feasible_high = hi * (1 - e)
                assert lo - 1e-12 <= p <= hi + 1e-12
                assert lo * (1 - e) - 1e-12 <= q <= feasible_low + 1e-12
                assert feasible_high - 1e-12 <= q <= hi + (1 - hi) * e + 1e-12
                rows.append(dict(p=p, fp=fp, fn=fn, eps=e, q=q, lower=lo, upper=hi))
    return rows


def decomposition_grid() -> list[dict]:
    rows = []
    for name, sc in SCENARIOS.items():
        result = differential_error(
            (sc.control, sc.fpr[0], sc.fnr[0]), (sc.treatment, sc.fpr[1], sc.fnr[1])
        )
        assert (
            abs(
                result["reported"]
                - sum(
                    result[k]
                    for k in (
                        "true_component",
                        "false_positive_component",
                        "false_negative_component",
                    )
                )
            )
            < 1e-12
        )
        rows.append(dict(scenario=name, **result))
    return rows
