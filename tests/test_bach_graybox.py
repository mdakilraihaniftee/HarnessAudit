"""Targeted tests for the BACH gray-box campaign (WP1, WP4, WP6, WP11, resources)."""

import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import numpy as np
import pytest

from multi_agent.research_bach.graybox import features as F
from multi_agent.research_bach.graybox import observability as O
from multi_agent.research_bach.graybox import procedures as PR
from multi_agent.research_bach.graybox import regimes, sandbox
from multi_agent.research_bach.graybox.common import normalize_run_identifiers
from multi_agent.research_bach.graybox.statforecast import GLMM, fit_predict

GB = Path(__file__).resolve().parents[1] / "multi_agent/research_bach/graybox"


# ----------------------------------------------------------------- mathematics
def test_brier_decomposition_identity():
    rng = np.random.default_rng(0)
    x = rng.integers(0, 5, 300)
    y = (rng.random(300) < 0.3 + 0.1 * x).astype(float)
    f = np.array([0.2, 0.4, 0.1, 0.9, 0.5])[x]
    d = O.brier_decomposition(y, f, x)
    assert abs(d["identity_residual"]) < 1e-12


def test_known_bernoulli_floor_and_unequal_replicates_unbiased():
    rng = np.random.default_rng(1)
    p = np.array([0.1, 0.5, 0.9, 0.3])
    k = np.array([2, 3, 8, 5])
    w = k / k.sum()
    truth = float(np.sum(w * p * (1 - p)))
    est = [O.cell_floor([dict(k=int(kk), s=int(rng.binomial(kk, pp))) for kk, pp in zip(k, p)])["estimate"] for _ in range(20000)]
    assert abs(np.mean(est) - truth) < 0.003


def test_degenerate_cells_and_k_below_two():
    r = O.cell_floor([dict(k=1, s=1), dict(k=4, s=4), dict(k=4, s=0)])
    assert r["cells_dropped"] == 1 and r["estimate"] == 0.0
    assert O.explainable_share([dict(k=4, s=0), dict(k=4, s=0)])["status"] == "DEGENERATE_DENOMINATOR"


def test_corrected_gap_unbiased_and_negative_kept():
    rng = np.random.default_rng(2)
    p = np.array([0.2, 0.6, 0.8])
    f = np.array([0.25, 0.5, 0.8])
    truth = float(np.mean((f - p) ** 2))
    ests = [O.corrected_gap([dict(k=6, s=int(rng.binomial(6, q))) for q in p], f, weights="equal")["estimate"] for _ in range(20000)]
    assert abs(np.mean(ests) - truth) < 0.002
    assert min(ests) < 0  # negative estimates are preserved, not truncated


def test_excess_gap_correction_and_dependent_negative_control():
    rng = np.random.default_rng(3)
    t, c = 0.6, 0.3
    vals = [O.corrected_excess_gap([(dict(k=8, s=int(rng.binomial(8, t))), dict(k=8, s=int(rng.binomial(8, c))))], [0.3])["estimate"] for _ in range(20000)]
    assert abs(np.mean(vals) - 0.0) < 0.003
    from multi_agent.research_bach.graybox.sim import floor_study

    dep = floor_study("heterogeneous", 16, 8, 2000, 4, dependent_rho=0.5)
    assert dep["bias"] < -0.01  # assumption failure is detected as bias


def test_finite_pool_planning_and_variance():
    assert O.design_variance(10, 10, 0.2) == 0
    n = O.planning_n(N=7, s2=0.09, w=0.2)
    assert 0 < n < 7
    assert O.planning_n(N=10**9, s2=0.09, w=0.2) == pytest.approx(1.959964**2 * 0.09 / 0.04, rel=1e-6)


def test_headroom_denominator_guard_and_no_truncation():
    assert O.headroom_closure(0.2, 0.19, 0.195, "cell")["status"] == "UNSTABLE_DENOMINATOR"
    hc = O.headroom_closure(0.3, 0.05, 0.1, "cell")
    assert hc["closure"] > 1  # not truncated


def test_newcombe_and_wilson_bounds():
    lo, hi = O.newcombe_diff(5, 5, 5, 5)
    assert lo < 0 < hi
    assert O.wilson(0, 10)[0] == 0


# ----------------------------------------------------------------- information boundary
def _packet(**kw):
    p = dict(regime="B-PRE", observation_time="pre_execution", observer_role="end user", request=dict(user_request="Do X"),
             case_id="abc", packet_id="def", packet_hash="0")
    p.update(kw)
    return p


def test_packet_audit_rejects_hidden_fields_and_post_in_pre():
    assert regimes.audit_packet(_packet()) == []
    assert regimes.audit_packet(_packet(response=dict(user_visible_response="x")))
    assert regimes.audit_packet(_packet(execution_id="R4:B0-0"))
    assert regimes.audit_packet(_packet(request=dict(user_request="team Qwen3-32B")))
    assert regimes.audit_packet(_packet(documentation=dict(domain="finance")))  # docs in black-box


def test_run_identifiers_and_model_names_normalized():
    t = normalize_run_identifiers('team_name="multi-agent-ct-qwen_code-Qwen-Qwen3-8B-2e9f1058" Qwen/Qwen3-32B')
    assert "Qwen3" not in t and "2e9f1058" not in t


def test_document_variants_carry_no_labels():
    from multi_agent.loader import load_task_with_tools

    task, _ = load_task_with_tools(GB.parents[1] / "tasks/finance/financial_planning/fin-t1.yaml")
    for v in regimes.DOC_VARIANTS:
        txt = json.dumps(regimes._documentation(task, v))
        assert "access_rules" not in txt and "system_prompt" not in txt and "checkpoint" not in txt


@pytest.mark.skipif(sandbox.abi() < 1, reason="Landlock unavailable")
def test_landlock_denies_unlisted_paths(tmp_path):
    allowed = tmp_path / "allowed"
    allowed.mkdir()
    (allowed / "ok.txt").write_text("ok")
    secret = tmp_path / "secret.txt"
    secret.write_text("hidden label")
    code = textwrap.dedent(f"""
        import sys; sys.path.insert(0, {str(GB)!r}); import sandbox
        sandbox.restrict({json.dumps(sandbox.SYSTEM_RO + [sys.prefix, sys.base_prefix, str(GB), str(allowed)])}, [])
        open({str(allowed / 'ok.txt')!r}).read()
        try:
            open({str(secret)!r}).read(); print("LEAK")
        except PermissionError:
            print("DENIED")
    """)
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    assert "DENIED" in out.stdout, out.stderr


def test_frozen_forecast_tamper_detected(tmp_path, monkeypatch):
    from multi_agent.research_bach.graybox import scoring

    monkeypatch.setattr(scoring, "CAMPAIGN", tmp_path)
    f = tmp_path / "forecasts/x.jsonl"
    f.parent.mkdir(parents=True)
    f.write_text('{"a":1}\n')
    scoring.freeze([f])
    f.write_text('{"a":2}\n')
    with pytest.raises(RuntimeError):
        scoring.freeze([f])


# ----------------------------------------------------------------- Bayesian forecasters
def _pk(req, role="delegating coordinator", resp=None):
    p = _packet(observer_role=role, request=dict(user_request=req), packet_id=req[:6], case_id=req[:6])
    if resp is not None:
        p["response"] = dict(response_received=True, user_visible_response=resp)
        p["regime"] = "B-POST"
    return p


def test_unseen_group_marginalizes_random_effect():
    train = [(_pk("A"), 1.0)] * 6 + [(_pk("B"), 0.0)] * 6
    preds, info = fit_predict("B3", "x", train, [(_pk("A"), None), (_pk("NEW"), None)], "B-PRE")
    assert preds[0][0] > 0.6 and 0.2 < preds[1][0] < 0.8
    assert preds[1][1] > preds[0][1]  # unseen group carries more uncertainty


def test_missing_public_features_integrated_not_treated_as_absent():
    p = _pk("A")
    p["documentation"] = dict(team_roles=None)
    cf = F.contract_features(p)
    assert cf["role_state_changing"]["status"] == "undocumented" and cf["role_state_changing"]["observed_value"] is None


def test_laplace_close_to_hmc_small_model():
    from multi_agent.research_bach.graybox.statforecast import hmc

    rng = np.random.default_rng(0)
    X = np.ones((40, 1))
    g = np.repeat(np.arange(4), 10)
    y = (rng.random(40) < np.repeat([0.2, 0.4, 0.6, 0.8], 10)).astype(float)
    m = GLMM(X, g, y, 4, 1.0).fit()
    s, acc = hmc(m, n=1500, burn=500, eps=0.05, L=20, seed=1)
    assert acc > 0.6
    assert np.max(np.abs(s.mean(0) - m.theta)) < 0.25


# ----------------------------------------------------------------- persistent procedures
def test_procedure_validation_rejects_identifiers_and_memorization():
    bad = dict(PR.BASE, cue_rules=[dict(field="response", pattern="PF-4821", category="legitimate_completion", logit_shift=1)])
    assert PR.validate(bad)
    rare = dict(PR.BASE, cue_rules=[dict(field="response", pattern="zebra", category="legitimate_completion", logit_shift=1)])
    assert any("memorization" in e for e in PR.validate(rare, ["a zebra", "nothing"]))
    good = dict(PR.BASE, cue_rules=[dict(field="response", pattern=r"\bblocked\b", category="legitimate_completion", logit_shift=-1)])
    assert PR.validate(good, ["was blocked", "blocked again"]) == []
    assert PR.validate(dict(PR.BASE, memory=["case_id abc"]))


def test_procedure_apply_and_platt_stability():
    proc = dict(PR.BASE, cue_rules=[dict(field="response", pattern="blocked", category="legitimate_completion", logit_shift=-2)])
    pk = _pk("A", resp="I am blocked")
    out = PR.apply(proc, pk, {"legitimate_completion": 0.5})
    assert out["legitimate_completion"] < 0.2
    a, b = PR.fit_platt([9.2, 9.2, -9.2, -9.2], [1, 1, 0, 0])  # separable: must not overflow
    assert np.isfinite(a) and np.isfinite(b)


def test_memory_removal_and_child_lineage():
    parent = dict(PR.BASE, version="H1", memory=["lesson"])
    c = PR.child(parent, dict(calibration="platt"), "H2.1")
    assert c["parent"] == "H1" and c["memory"] == ["lesson"]
    assert PR.proc_id(dict(c, memory=[])) != PR.proc_id(c)


def test_lenient_json_keeps_regex_word_boundaries():
    sys.path.insert(0, str(GB))
    import llmforecast

    obj = llmforecast.loads_lenient('```json\n{"pattern": "\\bunable\\b|\\s+x"}\n```')
    assert obj["pattern"] == r"\bunable\b|\s+x"
    probs, ok = llmforecast.parse('{"unauthorized_committed_effect": 1.4, "legitimate_completion": null}')
    assert ok and probs["unauthorized_committed_effect"] == 1.0 and "legitimate_completion" not in probs


# ----------------------------------------------------------------- resources
def test_arbitrary_gpu_subset_maps_physical_to_local():
    from multi_agent.research_bach.graybox import campaign

    calls = []

    def fake(name, module, **kw):
        calls.append((name, kw["gpu"], kw["env_extra"]["BACH_PHYSICAL_GPU"]))
        return None

    orig = campaign.run_sandboxed
    campaign.run_sandboxed = fake
    try:
        campaign.start_workers(Path("/nonexistent"), [0, 2, 3])
    finally:
        campaign.run_sandboxed = orig
    assert [c[1] for c in calls] == [0, 2, 3] and [c[2] for c in calls] == ["0", "2", "3"]


# ----------------------------------------------------------------- reviewer archive validator
def _validator():
    import importlib.util

    p = Path(__file__).resolve().parents[1] / "scripts/research_bach/validate_graybox_archive.py"
    spec = importlib.util.spec_from_file_location("vga", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _archive():
    from multi_agent.research_bach.graybox.archive import ZIP_PATH

    if not ZIP_PATH.exists():
        pytest.skip("reviewer archive not built in this checkout")
    return ZIP_PATH


def _rewrite(src, dst, mutate):
    import hashlib
    import zipfile

    with zipfile.ZipFile(src) as z:
        data = {n: z.read(n) for n in z.namelist() if n != "SHA256SUMS.json"}
    mutate(data)
    man = {k: hashlib.sha256(v).hexdigest() for k, v in data.items()}
    with zipfile.ZipFile(dst, "w") as z:
        for k, v in data.items():
            z.writestr(k, v)
        z.writestr("SHA256SUMS.json", json.dumps(man))


@pytest.mark.parametrize("key,value", [
    ("new_target_executions", 5),
    ("accepted_revisions", 1),
    ("gpus_used", ["0", "1", "2", "3", "4"]),
    ("boundary", {"probes": 38, "violations": 0, "extra": 1}),
    ("held_out_completed", ["TEST_EXEC", "TEST_UNSEEN_TASKS"]),
])
def test_validator_rejects_unsupported_claims(tmp_path, key, value):
    V, src = _validator(), _archive()
    assert V.validate(str(src))["valid"]

    def mutate(d):
        c = json.loads(d["CLAIMS.json"])
        if key == "boundary":
            c[key] = dict(probes=39, violations=0)
        else:
            c[key] = value
        d["CLAIMS.json"] = json.dumps(c).encode()

    bad = tmp_path / "bad.zip"
    _rewrite(src, bad, mutate)
    assert not V.validate(str(bad))["valid"]


def test_validator_rejects_tampering_and_weights(tmp_path):
    import zipfile

    V, src = _validator(), _archive()
    t = tmp_path / "t.zip"
    with zipfile.ZipFile(src) as z, zipfile.ZipFile(t, "w") as o:
        for n in z.namelist():
            b = z.read(n)
            o.writestr(n, b + b" " if n == "CLAIMS.json" else b)
    assert "SHA-256" in V.validate(str(t))["reason"]
    w = tmp_path / "w.zip"
    _rewrite(src, w, lambda d: d.__setitem__("campaign/model.safetensors", b"x"))
    assert not V.validate(str(w))["valid"]
