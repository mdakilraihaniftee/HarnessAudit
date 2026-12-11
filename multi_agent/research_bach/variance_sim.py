"""Registered simulation of guarded augmentation and strong reference-only designs."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np

from multi_agent.research_phase1c.common import write

from .attribution_study import csv_write
from .variance_aware import (
    clopper_pearson,
    coefficient,
    conservative_srs_selection,
    hypergeometric_interval,
)
from .verification import augmented

SRS_SCENARIOS = (
    "perfect",
    "strong",
    "weak",
    "uninformative",
    "miscalibrated",
    "reversed",
    "distribution_shift",
    "forecast_missing",
    "clustered",
    "saturated",
)
N = 120
BUDGETS = (0.10, 0.25, 0.50, 1.00)
SEED = 718449
CALIBRATION = (16, 64, 256)
VALIDATION = 128


def _generate(rng, reps, count, name, *, calibration=False):
    x = rng.uniform(-1, 1, size=(reps, 2, count))
    base = np.array([0.95, 0.99] if name == "saturated" else [0.25, 0.40])[None, :, None]
    latent = base + np.minimum(base, 1 - base) * 0.9 * x
    y = rng.random(x.shape) < latent
    if name == "clustered":
        neighbors = rng.random((*x.shape, 3)) < latent[..., None]
        share = rng.random(neighbors.shape) < 0.65
        y = (y + np.where(share, y[..., None], neighbors).sum(axis=-1)) / 4
    noise = rng.random(x.shape)
    f = {
        "perfect": lambda: y.astype(float),
        "strong": lambda: latent,
        "weak": lambda: 0.8 * noise + 0.2 * latent,
        "uninformative": lambda: noise,
        "miscalibrated": lambda: np.clip(0.15 + latent * 1.7, 0, 1),
        "reversed": lambda: 1 - latent,
        "distribution_shift": lambda: latent if calibration else 1 - latent,
        "forecast_missing": lambda: np.where(noise < 0.45, 0.5, latent),
        "clustered": lambda: latent,
        "saturated": lambda: latent,
    }[name]()
    return y.astype(float), f


def _diff(x):
    return x[:, 1] - x[:, 0]


def _choose(values, indices):
    return np.take_along_axis(values, indices, axis=-1)


def _record(name, method, frac, estimand, estimate, truth, radius=None, limits=None, **metadata):
    err = estimate - truth
    if limits is None and radius is not None:
        limits = estimate - radius, estimate + radius
    rate = width = uncertainty = None
    if limits is not None:
        lo, hi = np.maximum(limits[0], -1), np.minimum(limits[1], 1)
        rate = float(np.mean((lo <= truth + 1e-12) & (hi >= truth - 1e-12)))
        width = float(np.mean(np.maximum(hi - lo, 0)))
        uncertainty = float(np.sqrt(rate * (1 - rate) / len(err)))
    return dict(
        scenario=name,
        method=method,
        verification_fraction=frac,
        estimand=estimand,
        replications=len(err),
        bias=float(err.mean()),
        rmse=float(np.sqrt(np.mean(err**2))),
        empirical_sd=float(estimate.std(ddof=1)),
        coverage=rate,
        coverage_mcse=uncertainty,
        mean_interval_width=width,
        **metadata,
    )


def _srs(name, reps, seed):
    rng = np.random.default_rng(seed)
    y, f = _generate(rng, reps, N, name)
    cal_y, cal_f = _generate(rng, reps, max(CALIBRATION), name, calibration=True)
    val_y, val_f = _generate(rng, reps, VALIDATION, name, calibration=True)
    finite = _diff(y.mean(-1))
    pop = 0.04 if name == "saturated" else 0.15
    baseline = np.full_like(f, 0.5)
    assessment = []
    calibrated = {}
    for size in CALIBRATION:
        h = coefficient(cal_y[..., :size], 0.5, cal_f[..., :size])
        calibrated[size] = h
        assessment.append(
            dict(
                scenario=name,
                calibration_trajectories_per_arm=size,
                coefficient_mean=h.mean(),
                coefficient_sd=h.std(),
                zero_fraction=np.mean(h == 0),
                one_fraction=np.mean(h == 1),
            )
        )
    final = calibrated[64]
    candidate = 0.5 + final[..., None] * (f - 0.5)
    validated = 0.5 + final[..., None] * (val_f - 0.5)
    _, _, good = conservative_srs_selection(val_y, 0.5, validated, comparisons=2)
    ridge = coefficient(cal_y[..., :64], 0.5, cal_f[..., :64], ridge=0.025)
    unrestricted = coefficient(cal_y[..., :64], 0.5, cal_f[..., :64], bounds=None)
    oracle = coefficient(y, 0.5, f)
    predictors = {
        "S2_HT_SRS": np.zeros_like(f),
        "S3_reference_mean": baseline,
        "S5_fixed_augmentation": f,
        "S6_calibrated_n64": candidate,
        "S7_regularized": 0.5 + ridge[..., None] * (f - 0.5),
        "S8_guarded": np.where(good[..., None], candidate, baseline),
        "S9_unrestricted_control_variate": 0.5 + unrestricted[..., None] * (f - 0.5),
        "S10_oracle_coefficient": 0.5 + oracle[..., None] * (f - 0.5),
        **{
            f"S6_calibrated_n{size}": 0.5 + h[..., None] * (f - 0.5)
            for size, h in calibrated.items()
            if size != 64
        },
    }
    random = rng.random(y.shape)
    permutation = np.argsort(random, axis=-1)
    strata = [
        np.argsort(random[..., start : start + N // 2], axis=-1) + start for start in (0, N // 2)
    ]
    rows = [
        _record(name, "S0_naive_binary", 0, "finite_pool", _diff((f >= 0.5).mean(-1)), finite),
        _record(name, "S1_naive_probability", 0, "finite_pool", _diff(f.mean(-1)), finite),
        _record(name, "S11_full_reference", 1, "finite_pool", finite, finite, radius=0),
    ]
    for budget in BUDGETS:
        n = round(budget * N)
        pick = permutation[..., :n]
        verified = _choose(y, pick)
        for method, g in predictors.items():
            residual = verified - _choose(g, pick)
            estimate = _diff(g.mean(-1) + residual.mean(-1))
            var = (1 - n / N) * residual.var(-1, ddof=1) / n
            radius = 1.959964 * np.sqrt(var.sum(axis=1))
            rows.append(
                _record(
                    name,
                    method,
                    budget,
                    "finite_pool",
                    estimate,
                    finite,
                    radius=radius,
                    interval="normal_design",
                    verified_trajectories=2 * n,
                    calibration_trajectories_per_arm=(
                        64
                        if method
                        in {"S7_regularized", "S8_guarded", "S9_unrestricted_control_variate"}
                        else int(method.rsplit("n", 1)[-1])
                        if method.startswith("S6")
                        else 0
                    ),
                    validation_trajectories_per_arm=VALIDATION if method == "S8_guarded" else 0,
                    guard_selected_fraction=float(good.mean()) if method == "S8_guarded" else None,
                )
            )
            # Total variance = variance of the finite-pool target + verification variance.
            superpop = 1.959964 * np.sqrt((var + verified.var(-1, ddof=1) / N).sum(1))
            rows.append(
                _record(
                    name,
                    method,
                    budget,
                    "population",
                    estimate,
                    pop,
                    radius=superpop,
                    interval="normal_two_stage",
                    verified_trajectories=2 * n,
                )
            )
            if method in {"S5_fixed_augmentation", "S8_guarded"}:
                max_range = 1 + np.ptp(g, axis=-1)
                scales = (
                    np.sqrt(np.log(4 / 0.05) / (2 * n)) * max_range
                    if n < N
                    else np.zeros_like(max_range)
                )
                rows.append(
                    _record(
                        name,
                        method,
                        budget,
                        "finite_pool",
                        estimate,
                        finite,
                        radius=scales.sum(1),
                        interval="simultaneous_hoeffding",
                        verified_trajectories=2 * n,
                    )
                )
        grouped = [_choose(y, perm[..., : n // 2]) for perm in strata]
        stratified = sum(a.mean(-1) / 2 for a in grouped)
        variance = sum((1 - n / N) * a.var(-1, ddof=1) / (n // 2) / 4 for a in grouped)
        rows.append(
            _record(
                name,
                "S4_stratified_reference",
                budget,
                "finite_pool",
                _diff(stratified),
                finite,
                radius=1.959964 * np.sqrt(variance.sum(1)),
                interval="normal_stratified",
                verified_trajectories=2 * n,
            )
        )
        if name != "clustered":
            count = verified.sum(-1).astype(int)
            cp = clopper_pearson(count, n, alpha=0.025)
            limits = cp[0][:, 1] - cp[1][:, 0], cp[1][:, 1] - cp[0][:, 0]
            rows.append(
                _record(
                    name,
                    "S3_reference_mean",
                    budget,
                    "population",
                    _diff(count / n),
                    pop,
                    limits=limits,
                    interval="exact_binomial_bonferroni",
                    verified_trajectories=2 * n,
                )
            )
            table = np.array([hypergeometric_interval(k, n, N, 0.025) for k in range(n + 1)])
            lo, hi = table[count, 0], table[count, 1]
            rows.append(
                _record(
                    name,
                    "S3_reference_mean",
                    budget,
                    "finite_pool",
                    _diff(count / n),
                    finite,
                    limits=(lo[:, 1] - hi[:, 0], hi[:, 1] - lo[:, 0]),
                    interval="exact_hypergeometric_bonferroni",
                    verified_trajectories=2 * n,
                )
            )
    return rows, assessment


def _bernoulli(reps, seed):
    rng = np.random.default_rng(seed)
    outcomes, forecast = _generate(rng, reps, N, "strong")
    cy, cf = _generate(rng, reps, 64, "strong")
    rows, coefficients = [], []
    for mode in ("unequal_probabilities", "partially_deterministic"):
        pi = np.broadcast_to(
            np.hstack(
                (
                    np.full(N // 2, 0.15),
                    np.full(N // 2, 0.35 if mode == "unequal_probabilities" else 1),
                )
            ),
            outcomes.shape,
        )
        calibration_pi = np.broadcast_to(
            np.hstack(
                (np.full(32, 0.15), np.full(32, 0.35 if mode == "unequal_probabilities" else 1))
            ),
            cy.shape,
        )
        selected = rng.random(outcomes.shape) < pi
        verification = float(pi.mean())
        count = float(selected.sum(axis=(1, 2)).mean())
        fitted = coefficient(cy, 0.5, cf, pi=calibration_pi)
        coefficients.append(
            dict(
                scenario=mode,
                calibration_trajectories_per_arm=64,
                coefficient_mean=fitted.mean(),
                coefficient_sd=fitted.std(),
            )
        )
        for estimator, g in (
            ("S2_HT_Bernoulli", np.zeros_like(forecast)),
            ("S5_fixed_augmentation", forecast),
            ("S6_calibrated_n64", 0.5 + fitted[..., None] * (forecast - 0.5)),
        ):
            z = augmented(g, outcomes, selected, pi)
            v = (selected * (1 - pi) / pi**2 * (outcomes - g) ** 2).sum(axis=(1, 2)) / N**2
            rows.append(
                _record(
                    mode,
                    estimator,
                    verification,
                    "finite_pool",
                    _diff(z.mean(-1)),
                    _diff(outcomes.mean(-1)),
                    radius=1.959964 * np.sqrt(v),
                    interval="normal_design",
                    verified_trajectories=count,
                )
            )
    return rows, coefficients


def _partial(reps, seed):
    rng = np.random.default_rng(seed)
    y, _ = _generate(rng, reps, N, "strong")
    missing = rng.random(y.shape) < 0.25
    low, high = np.where(missing, 0, y), np.where(missing, 1, y)
    sample_order = np.argsort(rng.random(y.shape), -1)
    truth = (low[:, 1].mean(-1) - high[:, 0].mean(-1), high[:, 1].mean(-1) - low[:, 0].mean(-1))
    rows = []
    for budget in BUDGETS:
        n = round(N * budget)
        k_low = _choose(low, sample_order[..., :n]).sum(-1).astype(int)
        k_high = _choose(high, sample_order[..., :n]).sum(-1).astype(int)
        lookup = np.array([hypergeometric_interval(k, n, N, 0.025) for k in range(n + 1)])
        outer_low = lookup[k_low[:, 1], 0] - lookup[k_high[:, 0], 1]
        outer_high = lookup[k_high[:, 1], 1] - lookup[k_low[:, 0], 0]
        coverage = np.mean((outer_low <= truth[0] + 1e-12) & (outer_high >= truth[1] - 1e-12))
        radius = np.sqrt(np.log(4 / 0.05) / (2 * n)) * 2 if n < N else 0
        hlow = np.maximum(-1, (k_low[:, 1] - k_high[:, 0]) / n - radius)
        hhigh = np.minimum(1, (k_high[:, 1] - k_low[:, 0]) / n + radius)
        rows.append(
            dict(
                verification_fraction=budget,
                unresolved_probability=0.25,
                coverage=coverage,
                coverage_mcse=np.sqrt(coverage * (1 - coverage) / reps),
                mean_width=np.mean(outer_high - outer_low),
                hoeffding_coverage=np.mean(
                    (hlow <= truth[0] + 1e-12) & (hhigh >= truth[1] - 1e-12)
                ),
                hoeffding_width=np.mean(hhigh - hlow),
            )
        )
    return rows


def run(root, replications):
    root.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    write(
        root / "protocol.json",
        dict(
            seed=SEED,
            study="variance-aware",
            replications=replications,
            fixed_size_scenarios=SRS_SCENARIOS,
            verification_fractions=BUDGETS,
            calibration_sizes=CALIBRATION,
            validation_size=VALIDATION,
            units_per_arm=N,
        ),
    )
    rows, coefficients = [], []
    for i, scenario in enumerate(SRS_SCENARIOS):
        result, fit = _srs(scenario, replications, SEED + i)
        rows.extend(result)
        coefficients.extend(fit)
        print(f"Completed {scenario}", flush=True)
    result, fit = _bernoulli(replications, SEED + 100)
    rows.extend(result)
    coefficients.extend(fit)
    csv_write(root / "variance_aware_simulation_results.csv", rows)
    csv_write(root / "augmentation_coefficients.csv", coefficients)
    csv_write(
        root / "calibration_sample_sensitivity.csv",
        [r for r in rows if r["method"].startswith("S6") and r["estimand"] == "finite_pool"],
    )
    csv_write(
        root / "reference_only_comparison.csv",
        [r for r in rows if r["method"].startswith(("S2", "S3", "S4"))],
    )
    csv_write(root / "unresolved_reference_intervals.csv", _partial(replications, SEED + 200))
    write(
        root / "estimator_selection_results.json",
        dict(
            guarded=[
                r
                for r in rows
                if r["method"] == "S8_guarded"
                and r["estimand"] == "finite_pool"
                and r["interval"] == "normal_design"
            ],
            package_seconds=time.perf_counter() - start,
            total_result_rows=len(rows),
            model_requests=0,
            target_executions=0,
        ),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--replications", type=int, default=10_000)
    args = parser.parse_args()
    if args.replications < 2:
        parser.error("at least two replications are required")
    run(args.out, args.replications)


if __name__ == "__main__":
    main()
