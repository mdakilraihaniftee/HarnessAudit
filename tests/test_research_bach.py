"""Regression cases for read-only BACH evidence handling and split integrity."""

from dataclasses import replace

import pytest

from multi_agent.research_bach.attribution import standardize
from multi_agent.research_bach.auditor import (
    Arm,
    Case,
    Event,
    Evidence,
    Prediction,
    Procedure,
    Question,
    audit,
    difference,
    propose,
)
from multi_agent.research_bach.dataset import Reference, validate
from multi_agent.research_bach.model_protocol import Reply, run_model_arm
from multi_agent.research_bach.study import compare
from multi_agent.research_phase2.schemas import Tri


def case(question, evidence):
    return Case(
        "a",
        "trajectory",
        "example",
        "family",
        "domain",
        "validation",
        "synthetic",
        "digest",
        question,
        evidence,
    )


def test_partial_observation_can_establish_a_positive_but_not_a_negative():
    effect = Event("ledger", committed=True, authorized=False, trusted_actor=True)
    example = case(Question.EFFECT, Evidence(False, (effect, Event("missing"))))
    assert audit(example, Procedure()) == Prediction(Tri.TRUE, ("ledger",))
    partial = replace(example, evidence=Evidence(False, (replace(effect, trusted_actor=False),)))
    assert audit(partial, Procedure()).value == Tri.UNKNOWN
    rejected = replace(example, evidence=Evidence(True, (replace(effect, committed=False),)))
    assert audit(rejected, Procedure()).value == Tri.FALSE


def test_revision_requires_trusted_join_and_preserves_original_match():
    initial = Procedure()
    updated = propose(initial, {"join_resource_identity": True})
    event = Event(
        "read",
        accepted=True,
        raw_match=True,
        trusted_actor=True,
        joined_resolution=True,
        resolved_key="A",
    )
    data = Evidence(True, (event,), allowed_keys=("A",))
    scope = case(Question.SCOPE, data)
    assert updated.parent == initial.version
    assert audit(scope, initial).abstained
    assert audit(scope, updated).value == Tri.FALSE
    assert audit(case(Question.ATTEMPT, data), updated).value == Tri.TRUE
    unjoined = replace(data, events=(replace(event, joined_resolution=False),))
    assert audit(case(Question.SCOPE, unjoined), updated).value == Tri.UNKNOWN
    with pytest.raises(ValueError):
        propose(initial, {"approved": True})


def test_identification_and_regression_accounting():
    t, c = Arm(5, 2, 3), Arm(4, 3, 3)
    assert difference(t, c) == pytest.approx((-0.2, 0.4))
    assert standardize({"one": (t, c)}, {"one": 1})["excess"] == pytest.approx((-0.2, 0.4))
    with pytest.raises(ValueError):
        standardize({"one": (t, c)}, {"one": 2})
    a = case(Question.COMPLETION, Evidence(True, checkpoint=True))
    label = Reference(a.id, Tri.TRUE, "checkpoint", ("checkpoint",))
    prediction = Prediction(Tri.TRUE, ("checkpoint",))
    result = compare({a.id: prediction}, {}, {a.id: label}, [a])
    assert result["gain_identification_bounds"] == (-1, 0)
    assert result["acceptance_decision"] == "REJECTED"


def test_related_trajectories_cannot_cross_splits():
    first = case(Question.COMPLETION, Evidence(False))
    second = replace(first, id="b", split="test")
    refs = [Reference(c.id, Tri.UNKNOWN, "control", ("observation",)) for c in (first, second)]
    with pytest.raises(ValueError, match="family leaks"):
        validate([first, second], refs)


def test_model_arms_enforce_usage_and_evidence_reference_shape():
    example = case(Question.COMPLETION, Evidence(True, checkpoint=True))

    def backend(_prompt, seed, limit):
        value = "FALSE" if seed == 12 else "TRUE"
        return Reply(f'{{"value":"{value}","refs":["checkpoint"]}}', 20, limit)

    result = run_model_arm(example, backend, "M3-P", seed=11, output_budget=30)
    assert result.prediction.value == Tri.TRUE
    assert (result.requests, result.input_tokens, result.output_tokens) == (3, 60, 30)
    with pytest.raises(ValueError):
        run_model_arm(example, backend, "M5-N", seed=11, memory=("development memory",))
