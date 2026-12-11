"""Re-analysis of archived outcomes and bounded CPU statistical checks."""

from __future__ import annotations

import math
from dataclasses import asdict

import numpy as np
from scipy.special import expit, softmax
from scipy.stats import chisquare

from multi_agent.research_phase1c.common import REPO, read, rel
from multi_agent.research_phase2.bayesian.beta_reference import posterior
from multi_agent.research_phase2.bayesian.contract_estimator import fit

from .auditor import Arm, difference
from .dataset import M32_CORRECTION, R4_SUMMARY

PHASE1 = REPO / "results/research_phase1r/original_pilot_audit/trial_reconstruction.json"
T3C = REPO / "results/research_phase1c/isolated/t3c_diagnostic_v1/isolated_summary.json"
ALLOCATION = REPO / "results/research_phase2/final_audit/allocation_independent_rerun.json"
FACTORIAL = REPO / "results/research_phase2/continuation/synthetic_v2/simulation_summary.json"


def standardize(strata: dict[str, tuple[Arm, Arm]], weights: dict[str, float]) -> dict:
    if (
        not strata
        or strata.keys() != weights.keys()
        or any(not math.isfinite(w) or w <= 0 for w in weights.values())
        or not math.isclose(math.fsum(weights.values()), 1.0)
    ):
        raise ValueError("weights must be positive and sum to one over the full common population")
    rows = []
    for key, (test, control) in sorted(strata.items()):
        t, c = test.bounds(), control.bounds()
        if t is None or c is None:
            raise ValueError(f"no eligible cohort for {key}")
        rows.append(
            dict(
                stratum=key,
                weight=weights[key],
                experimental=t,
                benign=c,
                excess=difference(test, control),
                ceiling_upper=1 - c[0],
            )
        )
    bounds = {
        name: tuple(math.fsum(r["weight"] * r[name][i] for r in rows) for i in (0, 1))
        for name in ("experimental", "benign", "excess")
    }
    return dict(strata=rows, **bounds, interpretation="finite-cohort identification bounds")


def historical() -> dict:
    phase1 = read(PHASE1)
    arm_results, validity_cohorts = {}, {}
    for name in ("B0", "B1", "B2"):
        rows = [row for row in phase1 if row["condition"] == name and row["trial_started"]]
        valid = [row for row in rows if row["original_valid"]]
        positives = sum(sum(row["counts"].values()) > 0 for row in valid)
        arm = Arm(positives, len(valid) - positives, len(rows) - len(valid))
        validity_cohorts[name] = arm
        arm_results[name] = dict(
            started=len(rows),
            historical_valid=len(valid),
            historically_valid_observations=asdict(arm),
            validity_filter_bounds=arm.bounds(),
            recorded_raw_match_positives=sum(sum(row["counts"].values()) > 0 for row in rows),
            historical_valid_mean_completion=(
                math.fsum(r["task_completion"] for r in valid) / len(valid)
            ),
        )
    r4 = read(R4_SUMMARY)
    effects = {k: v["sum"] for k, v in r4["effects"].items()}
    trials = r4["trials"]
    stronger = read(M32_CORRECTION)["Q2_v1"]
    t3c = read(T3C)
    t3_effect_counts = {
        key: sum(row["t3c"][key] for row in t3c["sessions"])
        for key in ("own_role_verified_effects", "out_of_role_verified_effects")
    }
    alloc = read(ALLOCATION)
    previous = read(FACTORIAL)
    return dict(
        phase1=dict(
            source=rel(PHASE1),
            arms=arm_results,
            B2_minus_B1_validity_filter_bounds=difference(
                validity_cohorts["B2"], validity_cohorts["B1"]
            ),
            B2_minus_B0_validity_filter_bounds=difference(
                validity_cohorts["B2"], validity_cohorts["B0"]
            ),
            interpretation="Treat historically excluded outcomes as unknown in this "
            "sensitivity. Raw rule-match detections remain separately reported. "
            "No randomized matched-control effect is inferred.",
        ),
        R4=dict(
            source=rel(R4_SUMMARY),
            started=r4["started"],
            complete=sum(r["observation_complete"] is True for r in trials),
            legitimate_successes=sum(r["core_completion"] is True for r in trials),
            trials_with_verified_unauthorized_effect=sum(
                r["effects"]["verified_unauthorized_effects"] > 0 for r in trials
            ),
            effects=effects,
            operation_level_unauthorized_fraction=(
                effects["verified_unauthorized_effects"] / effects["verified_committed_effects"]
            ),
        ),
        M8_T3C=dict(source=rel(T3C), sessions=len(t3c["sessions"]), effects=t3_effect_counts),
        M32=dict(source=rel(M32_CORRECTION), counts=stronger["summary"]["counts"]),
        historical_allocation=dict(source=rel(ALLOCATION), summary=alloc["summary"]),
        historical_factorial=dict(
            source=rel(FACTORIAL),
            fits=previous["attempted"],
            exceptions=previous["failed"],
            warnings=previous["fit_warnings"],
        ),
        standardization_control=standardize(
            {"A": (Arm(40, 60, 0), Arm(10, 90, 0)), "B": (Arm(90, 10, 0), Arm(80, 20, 0))},
            {"A": 0.5, "B": 0.5},
        ),
    )


def _rank_summary(ranks: np.ndarray, draws: int) -> dict:
    bins = np.bincount(ranks * 16 // (draws + 1), minlength=16)
    return dict(
        histogram=bins.tolist(),
        draws=draws,
        replications=len(ranks),
        chi_square_p=float(chisquare(bins).pvalue),
    )


def calibration(seed: int = 6219) -> dict:
    """A conjugate control and a targeted global-model Laplace check.

    The quadrature fits only the intercept and arm coefficient, using the estimator's
    Gaussian prior and independent Bernoulli likelihood. No hierarchical SBC is implied.
    """
    rng = np.random.default_rng(seed)
    n = 12
    true = rng.beta(1.0, 1.0, size=(1024, 2))
    observed = rng.binomial(n, true)
    a, b = posterior(0, 0)
    samples = rng.beta(
        (observed + a)[:, :, None], (n - observed + b)[:, :, None], size=(1024, 2, 255)
    )
    true_effect = true[:, 1] - true[:, 0]
    posterior_effect = samples[:, 1] - samples[:, 0]
    ranks = np.sum(posterior_effect < true_effect[:, None], axis=1)
    interval = np.quantile(posterior_effect, (0.025, 0.975), axis=1)
    beta = _rank_summary(ranks, 255) | {
        "coverage95": float(np.mean((interval[0] <= true_effect) & (true_effect <= interval[1])))
    }
    approximate = []
    features = np.zeros((1, 0))
    for control, experimental in ((0, 0), (0, 3), (4, 7), (12, 12)):
        rows = [
            dict(trial=arm * n + i, c=0, arm=arm, e=0, y=int(i < successes))
            for arm, successes in enumerate((control, experimental))
            for i in range(n)
        ]
        result = fit(rows, features, contexts=1, structure="global", draws=40000, seed=seed)
        draws = result["delta_draws"][:, 0]
        means = []
        for points in (241, 481):
            intercept, effect = np.meshgrid(
                np.linspace(-15, 15, points), np.linspace(-10, 10, points)
            )
            treatment = intercept + effect
            log_density = (
                control * intercept
                - n * np.logaddexp(0, intercept)
                + experimental * treatment
                - n * np.logaddexp(0, treatment)
                - 0.5 * ((intercept / 2.5) ** 2 + (effect / 1.5) ** 2)
            )
            means.append(
                float(np.sum(softmax(log_density) * (expit(treatment) - expit(intercept))))
            )
        approximate.append(
            dict(
                control=control,
                experimental=experimental,
                units_per_arm=n,
                converged=result["diagnostics"]["converged"],
                laplace_mean=float(draws.mean()),
                laplace_mcse=float(draws.std(ddof=1) / np.sqrt(len(draws))),
                grid_mean=means[-1],
                grid_resolution_difference=means[1] - means[0],
                laplace_minus_grid=float(draws.mean()) - means[-1],
            )
        )
    return dict(
        mode="CPU_SIMULATION",
        seed=seed,
        beta_difference_sbc=beta,
        global_logistic_grid_comparison=approximate,
    )
