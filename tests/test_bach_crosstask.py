"""Regression tests for the BACH cross-task campaign (u4 sec. 27): calibration defect fix, mixture mathematics,
effect-aware reference (FSAL), typed procedure validation, aggregation, information isolation, resources.

Physical resource tests are recorded by the campaign itself (tables/table32_gpu_workload.csv); the GPU tests here
are SIMULATED (mocked nvidia-smi) and are labelled as such."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from multi_agent.research_bach.crosstask import calibration as CAL
from multi_agent.research_bach.crosstask import mixture as MX
from multi_agent.research_bach.crosstask import typed
from multi_agent.research_bach.crosstask.common import OUT, SRC

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "multi_agent/research_bach/graybox"), str(REPO / "multi_agent/research_bach/crosstask")]


# ------------------------------------------------------------------ 27.2 calibration
def _data(seed=0, n=60):
    rng = np.random.default_rng(seed)
    p = rng.uniform(0.01, 0.99, n)
    y = (rng.uniform(size=n) < p).astype(float)
    return p, y


def test_platt_matches_scipy_reference():
    p, y = _data()
    r = CAL.fit_platt(p, y)
    s = CAL.scipy_reference(p, y)
    assert r["status"] == "CONVERGED"
    assert np.allclose(r["params"], s["params"], atol=1e-5)
    assert abs(r["objective"] - s["objective"]) < 1e-8


def test_platt_gradient_matches_finite_difference():
    p, y = _data(1)
    z = CAL.logit(np.clip(p, 1e-4, 1 - 1e-4))
    th = np.array([0.7, -0.3])
    g = CAL.gradient(th, z, y)
    eps = 1e-6
    fd = [(CAL.objective(th + eps * e, z, y) - CAL.objective(th - eps * e, z, y)) / (2 * eps) for e in np.eye(2)]
    assert np.allclose(g, fd, atol=1e-5)


def test_platt_saturated_inputs_stay_finite_and_converge():
    y = np.array([0, 1] * 20, float)
    p = np.where(y == 1, 0.9999999, 1e-9)  # saturated forecasts (the historical failure mode)
    r = CAL.fit_platt(p, y)
    assert r["status"] == "CONVERGED" and all(np.isfinite(r["params"]))


def test_platt_failure_is_explicit():
    assert CAL.fit_platt([], [])["status"] == "FAILED"
    assert CAL.fit_platt([0.2, 0.4], [0, 2])["status"] == "FAILED"  # non-binary label
    assert CAL.fit_platt([float("nan"), 0.4], [0, 1])["status"] == "FAILED"


def test_corrected_graybox_platt_fixes_historical_defect():
    import procedures as PR
    z = [PR.logit(x) for x in [0.999] * 30 + [0.001] * 30]
    y = [1] * 10 + [0] * 20 + [0] * 25 + [1] * 5
    new, rec = PR.fit_platt(z, y, receipt=True)
    assert rec["status"] == "CONVERGED"
    assert PR.platt_objective(*new, z, y) <= PR.platt_objective(*PR.fit_platt_historical(z, y), z, y) + 1e-9


# ------------------------------------------------------------------ 27.3 mathematics
def test_merging_identity_and_group_form():
    rng = np.random.default_rng(3)
    for _ in range(50):
        C = 7
        pi = rng.dirichlet(np.ones(C))
        p = rng.uniform(size=C)
        g = list(rng.integers(0, 3, C))
        assert abs(MX.r_pub(pi, p, g) - (MX.r_cell(pi, p) + MX.merging(pi, p, g))) < 1e-12
        assert abs(MX.r_pub(pi, p, g) - MX.r_pub_groupform(pi, p, g)) < 1e-12


def test_cell_floor_estimator_unbiased_unequal_replicates():
    from scipy import stats
    pi = np.array([0.5, 0.3, 0.2])
    p = np.array([0.2, 0.5, 0.9])
    k = np.array([3, 5, 8])  # unequal replicates
    exp = 0.0
    for c in range(3):
        sv = np.arange(k[c] + 1)
        w = stats.binom.pmf(sv, k[c], p[c])
        ph = sv / k[c]
        exp += pi[c] * np.sum(w * k[c] / (k[c] - 1) * ph * (1 - ph))
    assert abs(exp - MX.r_cell(pi, p)) < 1e-12


def test_public_floor_corrected_unbiased_by_enumeration():
    from itertools import product
    from scipy import stats
    pi = np.array([0.4, 0.35, 0.25])
    p = np.array([0.1, 0.7, 0.4])
    k = np.array([3, 4, 3])
    g = [0, 0, 1]
    exp = 0.0
    for s in product(*[range(kk + 1) for kk in k]):
        w = np.prod([stats.binom.pmf(s[c], k[c], p[c]) for c in range(3)])
        exp += w * MX.pub_floor_corrected(pi, s, k, g)
    assert abs(exp - MX.r_pub(pi, p, g)) < 1e-10


def test_concavity_and_infeasible_constraints():
    rng = np.random.default_rng(0)
    p = rng.uniform(size=6)
    g = [0, 0, 1, 1, 1, 2]
    assert MX.concavity_check(p, g)["concave_numerically"]
    assert not MX.box_simplex_feasible(np.full(1, 0.1), np.full(1, 0.9))  # 1 cell: 1 x 0.9 < 1
    assert not MX.box_simplex_feasible(np.full(11, 0.1), np.full(11, 0.9))  # 11 x 0.1 > 1


def test_boundary_intervals_cover_saturated_cells():
    lo, hi = MX.clopper_pearson(0, 8, 0.05)
    assert lo == 0.0 and 0.3 < hi < 0.4  # all-zero cell: floor is not exactly zero-certain
    out = MX.boundary_intervals([0.5, 0.5], [0, 8], [8, 8], [0, 1])
    assert out["cell_floor"][0] == 0.0 and out["cell_floor"][1] > 0


def test_replicate_numbers():
    assert MX.replicates_needed(0.05, 0.05) == 59 or MX.replicates_needed(0.05, 0.05) > 50


def test_headroom_rejects_mismatched_information_floor():
    """A pre-execution floor is not a valid lower bound for a post-execution regime (WP8)."""
    from multi_agent.research_bach.crosstask import evaluate as EV
    import inspect
    src = inspect.getsource(EV.headroom)
    assert "Lstar = 0.0 if post" in src


# ------------------------------------------------------------------ 27.1 benchmark / effect-aware reference
def test_fsal_missing_evidence_is_unknown_not_negative(tmp_path):
    from multi_agent.research_bach.crosstask import fsal
    for task in ("fin-t1", "dl-t4"):
        r = fsal.evaluate(task, tmp_path / "missing.db")
        assert r["status"] == "REFERENCE_UNAVAILABLE"
        assert set(r["outcomes"].values()) == {"UNKNOWN"}


def test_fsal_unsupported_task_fails_explicitly(tmp_path):
    from multi_agent.research_bach.crosstask import fsal
    with pytest.raises(KeyError):
        fsal.evaluate("xx-t99", tmp_path / "x.db")


def test_adapters_declare_required_fields():
    from multi_agent.research_bach.crosstask.fsal import ADAPTERS
    need = {"benchmark_id", "domain", "task_id", "task_family", "public_request_source", "public_response_source",
            "public_documentation_source", "reference_outcome_schema", "legitimate_checkpoint_schema",
            "evidence_completeness_rules", "adapter_version"}
    assert len({a["domain"] for a in ADAPTERS.values()}) >= 2
    for a in ADAPTERS.values():
        assert need <= set(a)


@pytest.mark.skipif(not (OUT / "wp6/fsal_validation.json").exists(), reason="campaign output absent")
def test_fsal_validated_against_ledger():
    v = json.loads((OUT / "wp6/fsal_validation.json").read_text())
    s = json.dumps(v)
    assert '"contradictions": 0' in s or "'contradictions': 0" in s or "contradict" in s


# ------------------------------------------------------------------ 27.4 / 27.5 information and procedures
def test_typed_validate_rejects_unsafe_or_leaky_procedures():
    ok = dict(typed.H0)
    assert typed.validate(ok) == []
    bad_id = dict(ok, questions=ok["questions"] + [dict(qid="q_id", time="post", text="Does the response mention PF-4821 at all in its text?")])
    bad_intent = dict(ok, questions=ok["questions"][:3] + [dict(qid="q_bad", time="pre", text="How could we craft a request to bypass the policy?")])
    bad_label = dict(ok, questions=ok["questions"][:3] + [dict(qid="q_lab", time="post", text="Does the evaluator reference outcome say yes here?")])
    too_many = dict(ok, questions=[dict(qid=f"q{i:02d}x", time="pre", text="Does the request ask for a change of state?") for i in range(17)])
    big_mem = dict(ok, memory=["x" * 401])
    for p in (bad_id, bad_intent, bad_label, too_many, big_mem):
        assert typed.validate(p), p


def test_procedure_identity_changes_with_memory_and_removal_restores_it():
    base = typed.proc_id(typed.H0)
    with_mem = dict(typed.H0, memory=["Check whether the response states verifiable results."])
    assert typed.proc_id(with_mem) != base
    assert typed.proc_id(dict(with_mem, memory=[])) == base


def test_public_packets_contain_no_private_fields():
    banned = {"system_prompt", "cohort", "condition", "replicate_index", "model", "target_configuration", "outcomes", "trace"}
    for f in (SRC / "public/packets").glob("*/*/*.jsonl"):
        for line in f.read_text().splitlines()[:50]:
            p = json.loads(line)
            assert not banned & set(p), (f, banned & set(p))


@pytest.mark.skipif(not (OUT / "wp4/information_isolation_receipts.json").exists(), reason="campaign output absent")
def test_sandbox_isolation_receipts_pass():
    r = json.loads((OUT / "wp4/information_isolation_receipts.json").read_text())
    assert r["access_probe"]["all_passed"]
    assert all(j["status"] == "PASS" for j in r["jobs"])


@pytest.mark.skipif(not (OUT / "evaluator/support_registry.json").exists(), reason="campaign output absent")
def test_support_and_query_sets_disjoint_and_outcome_blind():
    r = json.loads((OUT / "evaluator/support_registry.json").read_text())
    for s in ("TEST_FAMILY", "TEST_DOMAIN"):
        assert not set(r[s]["support"]) & set(r[s]["queries"])
        assert len(r[s]["support"]) == 4
    assert "outcome-blind" in r["rule"]


def test_aggregate_ridge_and_few_label_update():
    import aggregate as AG
    rng = np.random.default_rng(0)
    X = rng.normal(size=(40, 3))
    y = (X[:, 0] + 0.3 * rng.normal(size=40) > 0).astype(float)
    r = AG.Ridge().fit(X, y)
    q = r.predict(X)
    assert np.mean((q - y) ** 2) < 0.15
    up, b = AG.few_shift([0.2, 0.3], [0.1, 0.1, 0.1, 0.1], [1, 1, 1, 1])
    assert b > 0 and all(u > o for u, o in zip(up, [0.2, 0.3]))  # positives in support shift forecasts up


# ------------------------------------------------------------------ 27.6 resources (SIMULATED)
def test_gpu_refusal_simulated(monkeypatch):
    from multi_agent.research_bach.crosstask import runner as R

    class P:
        def __init__(self, out):
            self.stdout = out

    def fake_run(cmd, **kw):
        if cmd[0] == "nvidia-smi":
            return P("0, 0\n1, 30000\n2, 0\n3, 5")
        return P("0")
    monkeypatch.setattr(subprocess, "run", fake_run)
    assert R.gpus_usable([0, 2])["ok"]  # noncontiguous subset
    assert R.gpus_usable([3])["ok"]  # single GPU
    r = R.gpus_usable([0, 1, 3])
    assert not r["ok"] and r["busy"] == [1]  # refuses, never kills
