"""Design-based attribution with exact or interval-valued independent references."""

from __future__ import annotations

from dataclasses import dataclass
from math import fsum, isfinite, log, sqrt

import numpy as np

UNVERIFIED = "not_sampled"
INTERVAL_STATUSES = {"intrinsic_gap", "adjudication_unresolved", "review_failed"}


def _probability(value: float) -> bool:
    return type(value) in (float, int) and isfinite(value) and 0 <= value <= 1


def reported_risk(risk: float, fpr: float, fnr: float) -> float:
    if not all(map(_probability, (risk, fpr, fnr))):
        raise ValueError("risk and error rates must be finite probabilities")
    return (1 - risk) * fpr + risk * (1 - fnr)


def differential_error(control: tuple, treatment: tuple) -> dict:
    cp, cfp, cfn = control
    tp, tfp, tfn = treatment
    delta = tp - cp
    measured = reported_risk(*treatment) - reported_risk(*control)
    return {
        "true": delta,
        "reported": measured,
        "bias": measured - delta,
        "true_component": (1 - tfp - tfn) * delta,
        "false_positive_component": (1 - cp) * (tfp - cfp),
        "false_negative_component": -cp * (tfn - cfn),
        "sign_reversal": delta * measured < 0,
    }


def risk_bounds(
    q_low: float, q_high: float, fpr_max: float, fnr_max: float
) -> tuple[float, float]:
    if (
        not all(map(_probability, (q_low, q_high, fpr_max, fnr_max)))
        or q_low > q_high
        or max(fpr_max, fnr_max) == 1
    ):
        raise ValueError("invalid observable interval or error bounds")
    return max(0, (q_low - fpr_max) / (1 - fpr_max)), min(1, q_high / (1 - fnr_max))


@dataclass(frozen=True)
class VerifiedItem:
    trajectory: str
    arm: str
    prediction: float
    inclusion_probability: float
    status: str = UNVERIFIED
    reference: tuple[float, float] | None = None
    weight: float = 1.0

    def __post_init__(self):
        if (
            not self.trajectory
            or self.arm not in {"control", "treatment"}
            or not _probability(self.prediction)
            or not _probability(self.inclusion_probability)
            or self.inclusion_probability <= 0
            or not isfinite(self.weight)
            or self.weight <= 0
        ):
            raise ValueError("invalid item, arm, weight, forecast or inclusion probability")
        if self.status == UNVERIFIED:
            if self.reference is not None or self.inclusion_probability == 1:
                raise ValueError("unsampled item cannot expose a label or have probability one")
        elif self.status == "exact":
            if self.reference not in {(0, 0), (1, 1)}:
                raise ValueError("an exact binary reference requires a singleton 0 or 1")
        elif self.status in INTERVAL_STATUSES:
            if self.reference != (0, 1):
                raise ValueError("an unresolved binary reference must retain both possibilities")
        else:
            raise ValueError("unknown reference status")


def augmented(prediction, reference, sampled, probability):
    """Vectorized contribution after input validation by the design or record adapter."""
    return prediction + np.where(sampled, (reference - prediction) / probability, 0)


def _arm(items: list[VerifiedItem]) -> dict:
    groups: dict[str, list[VerifiedItem]] = {}
    for item in items:
        groups.setdefault(item.trajectory, []).append(item)
    if not groups:
        raise ValueError("both arms must contain eligible items")
    total = fsum(item.weight for item in items)
    means, variances = [0.0, 0.0], [0.0, 0.0]
    squared_ranges = 0.0
    verified = 0
    for group in groups.values():
        first = group[0]
        probability, sampled = first.inclusion_probability, first.status != UNVERIFIED
        if any(
            item.inclusion_probability != probability or (item.status != UNVERIFIED) != sampled
            for item in group
        ):
            raise ValueError("one verification draw and probability are required per trajectory")
        cluster_weight = fsum(item.weight for item in group) / total
        forecast = fsum(item.weight * item.prediction for item in group) / total
        if probability < 1:
            squared_ranges += (max(forecast, cluster_weight - forecast) / probability) ** 2
        verified += int(sampled)
        for i in (0, 1):
            residual = (
                fsum(item.weight * item.reference[i] for item in group) / total - forecast
                if sampled
                else 0.0
            )
            means[i] += forecast + residual / probability
            variances[i] += (1 - probability) / probability**2 * residual**2
    return dict(
        estimated_endpoints=means,
        variance_estimates=variances,
        squared_ranges=squared_ranges,
        trajectories=len(groups),
        verified=verified,
    )


def estimate(items: list[VerifiedItem], alpha: float = 0.05) -> dict:
    """Finite-pool estimates and a simultaneous outer interval for independent cluster draws."""
    if not 0 < alpha < 1:
        raise ValueError("alpha must be strictly between zero and one")
    by_arm = {arm: [i for i in items if i.arm == arm] for arm in ("control", "treatment")}
    c, t = by_arm.values()
    if {i.trajectory for i in c} & {i.trajectory for i in t}:
        raise ValueError("a trajectory cannot appear in both arms")
    control, treatment = _arm(c), _arm(t)
    cl, cu = control["estimated_endpoints"]
    tl, tu = treatment["estimated_endpoints"]
    lower, upper = tl - cu, tu - cl
    radius = sqrt(log(2 / alpha) * (control["squared_ranges"] + treatment["squared_ranges"]) / 2)
    outer = max(-1, lower - radius), min(1, upper + radius)
    return dict(
        control=control,
        treatment=treatment,
        estimated_endpoints=(lower, upper),
        outer_confidence_interval=outer if outer[0] <= outer[1] else (-1, 1),
        alpha=alpha,
        scope="finite_pool_independent_trajectory_verification",
    )
