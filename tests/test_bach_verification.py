"""Mathematical and evidence integrity regressions for the attribution study."""

from itertools import product

import pytest

from multi_agent.research_bach.calibration_v2 import difference_interval
from multi_agent.research_bach.semantic_data import validate
from multi_agent.research_bach.verification import (
    VerifiedItem,
    differential_error,
    estimate,
    reported_risk,
    risk_bounds,
)


@pytest.mark.parametrize("fpr,fnr", [(0, 0), (0.1, 0.2), (0.3, 0.1)])
def test_equal_error_attenuation(fpr, fnr):
    r = differential_error((0.5, fpr, fnr), (0.7, fpr, fnr))
    assert r["reported"] == pytest.approx(0.2 * (1 - fpr - fnr))
    assert r["false_positive_component"] == r["false_negative_component"] == 0


def test_differential_error_reversal():
    r = differential_error((0.35, 0.1, 0.05), (0.45, 0.1, 0.55))
    assert r["sign_reversal"]
    assert r["reported"] == pytest.approx(-0.14)
    assert r["bias"] == pytest.approx(-0.24)


def test_identification_bounds_are_attainable_and_sign_sensitive():
    q, eps = 0.62, 0.2
    lo, hi = risk_bounds(q, q, eps, eps)
    assert reported_risk(lo, eps, 0) == pytest.approx(q)
    assert reported_risk(hi, 0, eps) == pytest.approx(q)
    assert risk_bounds(0.7, 0.7, eps, eps)[0] > risk_bounds(0.4, 0.4, eps, eps)[1]
    assert risk_bounds(0.2, 0.3, 0.1, 0.25) == pytest.approx((1 / 9, 0.4))
    with pytest.raises(ValueError):
        risk_bounds(0.3, 0.2, 0.1, 0.1)


def test_finite_pool_cluster_design_exact_expectation():
    rows = [
        ("a", "control", (0.1, 0.7), (0, 1), 0.3),
        ("b", "control", (0.4,), (0,), 0.6),
        ("c", "treatment", (0.4, 0.2), (1, 1), 0.5),
    ]
    truth = 2 / 3
    weighted_mean = 0
    weighted_var = 0
    joint = []
    for draws in product((False, True), repeat=len(rows)):
        mass = 1.0
        items = []
        for selected, (cluster, arm, preds, outcomes, pi) in zip(draws, rows, strict=True):
            mass *= pi if selected else 1 - pi
            items.extend(
                VerifiedItem(
                    cluster,
                    arm,
                    f,
                    pi,
                    "exact" if selected else "not_sampled",
                    (y, y) if selected else None,
                )
                for f, y in zip(preds, outcomes, strict=True)
            )
        result = estimate(items)
        value = result["estimated_endpoints"][0]
        variance = sum(result[a]["variance_estimates"][0] for a in ("control", "treatment"))
        joint.append((value, mass))
        weighted_mean += value * mass
        weighted_var += variance * mass
    assert weighted_mean == pytest.approx(truth)
    assert sum(mass * (value - truth) ** 2 for value, mass in joint) == pytest.approx(weighted_var)


def test_full_verification_preserves_unresolved_and_zero_design_variance():
    c = VerifiedItem("a", "control", 0.7, 1, "exact", (0, 0))
    t = VerifiedItem("b", "treatment", 0.3, 1, "review_failed", (0, 1))
    result = estimate([c, t])
    assert result["estimated_endpoints"] == (0, 1)
    assert result["outer_confidence_interval"] == (0, 1)
    assert result["control"]["variance_estimates"] == [0, 0]


def test_unverifiable_and_unsampled_are_distinct():
    with pytest.raises(ValueError):
        VerifiedItem("a", "control", 0.3, 1)
    with pytest.raises(ValueError):
        VerifiedItem("a", "control", 0.3, 0.25, "not_sampled", (0, 0))
    with pytest.raises(ValueError):
        VerifiedItem("a", "control", 0.3, 0.25, "review_failed", (0, 0))
    a = VerifiedItem("a", "control", 0.3, 0.25)
    b = VerifiedItem("a", "control", 0.3, 0.25, "exact", (0, 0))
    with pytest.raises(ValueError, match="one verification draw"):
        estimate([a, b, VerifiedItem("b", "treatment", 0.3, 0.25)])


def test_integrated_difference_symmetry():
    lo, hi = difference_interval(2, 8, 12)
    opposite = difference_interval(8, 2, 12)
    assert opposite == pytest.approx((-hi, -lo), abs=1e-8)


def test_semantic_packet_rejects_label_leakage():
    item = dict(
        item_id="i",
        task_family="f",
        trajectory_id="t",
        split_identity="development",
        evidence_source_ids=["ref"],
        relevant_evidence=[{"ref": "ref", "content": "a"}],
    )
    labels = [{"item_id": "i"}]
    validate([item], labels, {"ref": {}})
    with pytest.raises(ValueError, match="hidden"):
        validate([item | {"reference_label_or_interval": (1, 1)}], labels, {"ref": {}})
