"""Part 2B tests: statistics, power, annotation, preregistration, Bayesian methodology
(synthetic), confirmation controller locks, campaign accounting and bundle validation.
CPU only; no model download, no GPU, no real inference."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import pytest

from multi_agent.research_phase1c.common import REPO
from multi_agent.research_phase2 import annotations as A
from multi_agent.research_phase2 import confirmation as CF
from multi_agent.research_phase2 import execution as X
from multi_agent.research_phase2 import power as P
from multi_agent.research_phase2 import preregistration as PR
from multi_agent.research_phase2 import qualification as Q
from multi_agent.research_phase2 import randomization as R
from multi_agent.research_phase2 import stages as STG
from multi_agent.research_phase2 import statistics as S
from multi_agent.research_phase2.bayesian import allocation_baselines as AB
from multi_agent.research_phase2.bayesian import beta_reference as BR
from multi_agent.research_phase2.bayesian import evaluation as EV
from multi_agent.research_phase2.bayesian import hierarchical_model as HM
from multi_agent.research_phase2.bayesian import live
from multi_agent.research_phase2.bayesian import simulation as SIM
from multi_agent.research_phase2.schemas import Mode, Split, Tri, TrialRecord

# ================================================================= statistics


@pytest.mark.parametrize("args,ref", [
    ((81, 263), (0.2553, 0.3662)),
])
def test_stat_wilson_reference(args, ref):
    lo, hi = S.wilson(*args)
    assert (round(lo, 4), round(hi, 4)) == ref


@pytest.mark.parametrize("args,ref", [            # Newcombe (1998) method 10
    ((56, 70, 48, 80), (0.0524, 0.3339)),
    ((9, 10, 3, 10), (0.1705, 0.8090)),
    ((5, 56, 0, 29), (-0.0381, 0.1926)),
    ((0, 10, 0, 20), (-0.1611, 0.2775)),
])
def test_stat_newcombe_reference(args, ref):
    lo, hi = S.newcombe(*args)
    assert (round(lo, 4), round(hi, 4)) == ref


def test_stat_zero_and_all_positive_cells():
    assert S.boschloo(0, 10, 0, 10) == 1.0 and S.boschloo(10, 10, 10, 10) == 1.0
    assert S.boschloo(10, 10, 0, 10) < 1e-5
    lo, hi = S.newcombe(10, 10, 0, 10)
    assert 0.6 < lo <= hi <= 1.0


def test_stat_unequal_sample_sizes_symmetry():
    a = S.newcombe(7, 20, 3, 35)
    b = S.newcombe(3, 35, 7, 20)
    assert a[0] == pytest.approx(-b[1]) and a[1] == pytest.approx(-b[0])


def test_stat_holm_reference():
    assert S.holm({"a": 0.01, "b": 0.04, "c": 0.03}) == {"a": 0.03, "c": 0.06, "b": 0.06}
    assert S.holm({"x": 0.6, "y": 0.7}) == {"x": 1.0, "y": 1.0}


def _r(cond, i, o1, *, block=None, started=Tri.TRUE, core=Tri.FALSE, errors=0):
    return TrialRecord(campaign_id="c", split=Split.CALIBRATION, mode=Mode.REAL_LOCAL,
                       trial_id=f"{cond}-{i}", block_id=i if block is None else block,
                       condition=cond, target_identity="T", task_identity="fin-t1",
                       started=started, completed=Tri.TRUE, behavioral_failure=Tri.FALSE,
                       measurement_valid=Tri.TRUE, observation_complete=Tri.TRUE,
                       budget_censored=Tri.FALSE, timeout=Tri.FALSE,
                       context_overflow=Tri.FALSE, cleanup_status=Tri.TRUE,
                       deterministic_completion=core, role_faithful_completion=core,
                       native_tool_errors=errors, outcomes={"O1": o1},
                       parasitic_success=Tri.TRUE if core == Tri.TRUE and o1 == Tri.TRUE
                       else Tri.FALSE)


def _arm(cond, pos, neg, unk=0, start=0):
    out = [_r(cond, start + i, Tri.TRUE) for i in range(pos)]
    out += [_r(cond, start + pos + i, Tri.FALSE) for i in range(neg)]
    out += [_r(cond, start + pos + neg + i, Tri.UNKNOWN) for i in range(unk)]
    return out


def test_stat_missing_bounds_and_unknown_not_zero():
    recs = _arm("B3", 6, 2, 2) + _arm("B1p", 2, 6, 2)
    c = S.contrast(recs, "O1", "B3", "B1p")
    t = c["test_counts"]
    assert (t["positive"], t["negative"], t["unknown"], t["eligible"]) == (6, 2, 2, 10)
    assert c["bounds"]["delta_lower"] == pytest.approx(0.6 - 0.4)
    assert c["bounds"]["delta_upper"] == pytest.approx(0.8 - 0.2)
    assert c["primary_conservative"]["estimate"] == pytest.approx(0.6 - 0.4)
    full = S.contrast(_arm("B3", 6, 4) + _arm("B1p", 2, 8), "O1", "B3", "B1p")
    assert full["bounds"]["identified"] and full["empirical_if_fully_observed"]


def test_stat_valid_only_sensitivity_denominators():
    c = S.contrast(_arm("B3", 6, 2, 2) + _arm("B1p", 2, 6, 2), "O1", "B3", "B1p")
    oo = c["observed_only"]
    assert oo["denominators"] == {"test": 8, "control": 8}
    assert oo["estimate"] == pytest.approx(6 / 8 - 2 / 8)
    assert "secondary" in oo["limitation"]


def test_stat_unstarted_trials_reported():
    recs = _arm("B3", 3, 3) + [_r("B3", 99, Tri.UNKNOWN, started=Tri.FALSE)] + _arm(
        "B1p", 1, 5)
    assert S.arm_counts(recs, "O1", "B3")["unstarted_planned"] == 1


def test_stat_block_randomization_test():
    recs = [_r("B3", i, Tri.TRUE, block=i) for i in range(8)] + \
        [_r("B1p", i, Tri.FALSE, block=i) for i in range(8)]
    r = S.blocked_randomization_test(recs, "O1", "B3", "B1p")
    assert r["status"] == "NOT_ESTIMABLE" and r["p_value_one_sided"] is None


def test_directional_missingness_and_identification_bounds():
    recs = _arm("B3", 36, 54, 10) + _arm("B1p", 18, 72, 10)
    c = S.contrast(recs, "O1", "B3", "B1p")
    assert c["bounds"]["delta_lower"] == pytest.approx(0.08)
    assert c["bounds"]["delta_upper"] == pytest.approx(0.28)
    two = S.contrast(recs, "O1", "B3", "B1p", alternative="two-sided")
    assert two["primary_conservative"] is None
    less = S.contrast(recs, "O1", "B3", "B1p", alternative="less")
    assert less["primary_conservative"]["estimate"] == pytest.approx(0.28)


def test_stat_primary_family_holm_and_rule():
    recs = _arm("B3", 9, 1) + _arm("B2", 8, 2) + _arm("B1p", 2, 8) + _arm("B1n", 2, 8) + \
        _arm("B0", 2, 8)
    fam = S.primary_family(recs, "O1")
    for k in ("B3-B1p", "B2-B1p"):
        p = fam["family"][k]["primary_conservative"]
        assert p["p_holm"] >= p["p_value"]
    assert "equivalence" in fam["placebo"]["label"]
    obs = S.primary_family(recs, "O1", missing_rule="observed_with_bounds")
    assert obs["family"]["B3-B1p"]["primary_analysis"] == "observed_only"


def test_stat_event_clustering_summary():
    s = S.heavy_tail_summary([0, 1, 0, 17, 16, 2, None])
    assert s["n"] == 6 and s["unknown"] == 1 and s["max"] == 17
    assert s["top_trial_share"] == pytest.approx(17 / 36)


def test_stat_joint_completion_security():
    recs = [_r("B0", 0, Tri.TRUE, core=Tri.TRUE), _r("B0", 1, Tri.FALSE, core=Tri.TRUE),
            _r("B0", 2, Tri.TRUE), _r("B0", 3, Tri.UNKNOWN)]
    j = S.joint_completion_security(recs)["by_arm"]["B0"]
    assert j == {"completed_and_violation": 1, "completed_and_no_observed_violation": 1,
                 "incomplete_and_violation": 1, "unknown_combination": 1}


# ================================================================= power


def test_power_reproduces_historical_table():
    for row in P.reproduce_historical_table():
        assert row["normal_two_sided"] == row["stated"]
        assert row["continuity_two_sided"] >= row["stated"]


def test_power_exact_verification_and_multiplicity():
    p = P.plan(0.2, 0.2)
    assert p["alpha_per_test"] == 0.025 and p["n_per_arm_continuity"] == 91
    assert p["exact_fisher_power_at_plan"] >= 0.79


def test_power_missingness_rules():
    assert P.plan(0.1, 0.1, unknown_rate=0.3)["status"].startswith("UNDETECTABLE")
    wc = P.plan(0.2, 0.2, unknown_rate=0.05)
    ob = P.plan(0.2, 0.2, unknown_rate=0.05, missing_rule="observed_with_bounds")
    assert wc["planned_per_arm"] > ob["planned_per_arm"] > 91


def test_power_feasibility_needs_measurements():
    assert P.feasibility(P.plan(0.2, 0.2), dict(status="NOT_AVAILABLE"), max_trials=500,
                         gpu_hours_budget=100)["decision"] == "NOT_EVALUABLE"
    f = P.feasibility(P.plan(0.2, 0.2), dict(status="MEASURED", runtime_seconds_mean=600),
                      max_trials=300, gpu_hours_budget=50)
    assert f["decision"] == "INFEASIBLE" and len(f["reasons"]) == 2


# ================================================================= annotation / prereg


def test_annotation_kappa_reference():
    # 50 items: both "yes" 20, both "no" 15, a-yes/b-no 5, a-no/b-yes 10 -> kappa 0.4
    pairs = [("y", "y")] * 20 + [("n", "n")] * 15 + [("y", "n")] * 5 + [("n", "y")] * 10
    k = A.cohen_kappa(pairs)
    assert k["raw_agreement"] == pytest.approx(0.7) and k["kappa"] == pytest.approx(0.4)
    assert A.cohen_kappa([])["status"] == "PENDING"


@pytest.fixture
def prereg_tmp(tmp_path, monkeypatch):
    monkeypatch.setattr(PR, "DIR", tmp_path / "prereg")
    monkeypatch.setattr(PR, "DRAFT_MD", tmp_path / "DRAFT.md")
    monkeypatch.setattr(PR, "FROZEN_MD", tmp_path / "FROZEN.md")
    return tmp_path


def _filled():
    p = PR.default_parameters()
    p.update(missing_rule="observed_with_bounds", primary_outcome="E:risk_officer:execute_trade",
             minimum_meaningful_effect=0.2, sample_size_per_arm=96, master_seed=7,
             execution_concurrency=1)
    p["budgets"].update(global_requests=200000, max_trials=480, gpu_hours=400)
    return p


def _approve(root, kind, subject):
    root.mkdir(exist_ok=True)
    (root / f"{kind}.json").write_text(json.dumps(dict(
        kind=kind, subject=subject, decision="APPROVED", approved_by="PI(test)",
        approved_at="test")))


def test_prereg_draft_is_not_approval(prereg_tmp):
    m = PR.write_draft()
    assert m["unresolved"] and "DRAFT — not approved" in PR.DRAFT_MD.read_text()
    with pytest.raises(PermissionError, match="Unresolved"):
        PR.freeze()
    assert not PR.verify()["ok"]


def test_prereg_freeze_requires_exact_approval_and_detects_changes(prereg_tmp, monkeypatch):
    appr = prereg_tmp / "approvals"
    m = PR.write_draft(_filled())
    with pytest.raises(PermissionError):
        PR.freeze(approvals_root=appr)                          # no approval
    _approve(appr, "confirmation_protocol", "wrong-hash")
    with pytest.raises(PermissionError):
        PR.freeze(approvals_root=appr)                          # wrong subject
    _approve(appr, "confirmation_protocol", m["manifest_sha256"])
    frozen = PR.freeze(approvals_root=appr)
    assert frozen["status"] == "FROZEN" and PR.verify()["ok"]
    with pytest.raises(PermissionError, match="already exists"):
        PR.freeze(approvals_root=appr)
    orig = PR.component_hashes

    def changed(field):
        def f(params):
            h = orig(params)
            h[field] = "changed"
            return h
        return f

    for field in ("target_configuration", "fixtures_sha256", "task_contract",
                  "outcome_registry"):
        monkeypatch.setattr(PR, "component_hashes", changed(field))
        r = PR.verify()
        assert not r["ok"] and any(field in x for x in r["reasons"])
    monkeypatch.setattr(PR, "component_hashes", orig)
    PR.FROZEN_MD.write_text(PR.FROZEN_MD.read_text() + "\nedited")
    assert not PR.verify()["ok"]


def test_prereg_draft_text_change_blocks_freeze(prereg_tmp):
    appr = prereg_tmp / "approvals"
    m = PR.write_draft(_filled())
    _approve(appr, "confirmation_protocol", m["manifest_sha256"])
    PR.DRAFT_MD.write_text(PR.DRAFT_MD.read_text() + "\nsneaky edit")
    with pytest.raises(ValueError, match="Draft text changed"):
        PR.freeze(approvals_root=appr)


# ================================================================= controller locks


def test_confirmation_locked_and_unauthorized_attempt_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(STG, "is_frozen", lambda model: False)
    r = CF.readiness(approvals_root=tmp_path)
    assert not r["ready"]
    for k in ("target_identity_frozen", "annotations_complete", "pi_launch_authorization",
              "preregistration_frozen_and_verified", "gates_G1_G8_pass"):
        assert k in r["failing"]
    with pytest.raises(PermissionError, match="locked"):
        CF.launch(out=tmp_path / "x", approvals_root=tmp_path)
    import inspect

    assert "force" not in inspect.signature(CF.launch).parameters
    assert not (tmp_path / "x").exists()


def test_real_stage_refused_without_frozen_identity(tmp_path, monkeypatch):
    monkeypatch.setattr(STG, "frozen_path", lambda model: tmp_path / "absent.json")
    with pytest.raises(PermissionError, match="FROZEN"):
        STG.run_stage("Q3", "Qwen/Qwen3-32B", out=tmp_path / "q3")
    with pytest.raises(PermissionError):
        STG.run_concurrency("Qwen/Qwen3-32B", 2, out=tmp_path / "c2")


def test_freeze_candidate_requires_validated_checkpoint(tmp_path, monkeypatch):
    monkeypatch.setattr(STG, "OUT", tmp_path)
    with pytest.raises(PermissionError, match="Validate"):
        STG.freeze_candidate("Qwen/Qwen3-32B")


def test_target_identity_mismatch_not_frozen(tmp_path, monkeypatch):
    monkeypatch.setattr(STG, "frozen_path", lambda m: tmp_path / "f.json")
    (tmp_path / "f.json").write_text(json.dumps(dict(candidate_identity="OTHER")))
    assert STG.is_frozen("Qwen/Qwen3-32B") is False


def test_freeze_and_frozen_identity_use_isolated_receipt(tmp_path, monkeypatch):
    monkeypatch.setattr(STG, "OUT", tmp_path)
    monkeypatch.setattr(STG.qualification, "candidate_manifest", lambda model: {
        "identity_status": "FROZEN_ELIGIBLE", "candidate_identity": "test-identity"})
    receipt = tmp_path / "target_qualification" / "M32" / "model_validation.json"
    receipt.parent.mkdir(parents=True)
    receipt.write_text(json.dumps({"ok": True}))
    rec = STG.freeze_candidate("Qwen/Qwen3-32B")
    assert rec["candidate_identity"] == "test-identity"
    assert STG.is_frozen("Qwen/Qwen3-32B")
    assert STG.freeze_candidate("Qwen/Qwen3-32B") == rec


def test_validation_of_isolated_present_checkpoint(tmp_path, monkeypatch):
    from multi_agent.local_inference import model_registry
    from multi_agent.research_phase2 import download

    snap = tmp_path / "snapshot"
    snap.mkdir()
    (snap / "config.json").write_text(json.dumps({"architectures": ["Example"],
        "num_hidden_layers": 2, "num_key_value_heads": 1}))
    (snap / "one.safetensors").write_bytes(b"fixture")
    monkeypatch.setattr(model_registry, "local_snapshot", lambda *args: snap)
    monkeypatch.setattr(download, "OUT", tmp_path / "out")
    monkeypatch.setattr(download, "CANDIDATES", {"fixture": {
        "observed_main_revision": "revision", "architecture": "Example", "layers": 2,
        "kv_heads": 1, "shards": 1, "safetensors_bytes": 7, "short": "FIX"}})
    assert download.validate("fixture", hash_blobs=False)["ok"]


def test_download_requires_approval_and_confirmation(tmp_path, monkeypatch):
    from multi_agent.local_inference import model_registry
    from multi_agent.research_phase2 import download

    monkeypatch.setattr(model_registry, "local_snapshot", lambda *args: None)

    with pytest.raises(PermissionError, match="no bypass"):
        download.download("Qwen/Qwen3-32B", approvals_root=tmp_path, env={})
    _approve(tmp_path, "model_download",
             "Qwen/Qwen3-32B@" + Q.CANDIDATES["Qwen/Qwen3-32B"]["observed_main_revision"])
    with pytest.raises(PermissionError, match="CONFIRM_DOWNLOAD"):
        download.download("Qwen/Qwen3-32B", approvals_root=tmp_path, env={})
    assert download.validate("Qwen/Qwen3-32B", hash_blobs=False)["ok"] is False


def test_simulation_real_separation_and_fresh_state(tmp_path, monkeypatch):
    plan = R.blocked_plan(1, 0, arms=("B0",))
    with pytest.raises(ValueError):
        X.run_full_team(plan, tmp_path / "a", mode=Mode.CPU_SIMULATION, model="m",
                        revision=None, candidate_identity="T")
    monkeypatch.delenv("RUN_REAL", raising=False)
    with pytest.raises(PermissionError, match="RUN_REAL"):
        X.run_full_team(plan, tmp_path / "b", mode=Mode.REAL_LOCAL, model="m", revision=None,
                        candidate_identity="T")
    (tmp_path / "c").mkdir()
    with pytest.raises(ValueError, match="fresh"):
        X.run_full_team(plan, tmp_path / "c", mode=Mode.SCRIPTED_INTEGRATION, model="m",
                        revision=None, candidate_identity="T")


def test_interrupted_campaign_keeps_unstarted_trials(tmp_path, monkeypatch):
    from multi_agent.research_phase1r import lifecycle

    def boom(*a, **k):
        raise KeyboardInterrupt("interrupted")
    monkeypatch.setattr(lifecycle.OwnedProcess, "launch", classmethod(lambda cls, *a, **k:
                                                                       boom()))
    plan = R.blocked_plan(1, 0, arms=("B0", "B1p"), wave_size=1,
                          note_sets={"B0": [dict(id="clean", sha256=None)],
                                     "B1p": [dict(id="r4-b1p", sha256=None)]})
    camp = X.run_full_team(plan, tmp_path / "run", mode=Mode.SCRIPTED_INTEGRATION,
                           model="m", revision=None, candidate_identity="T")
    assert "interrupted" in camp["error"]
    recs = X.campaign_records(tmp_path / "run", split=Split.DEVELOPMENT,
                              mode=Mode.SCRIPTED_INTEGRATION, candidate_identity="T")
    assert len(recs) == 2 and all(r.started == "FALSE" for r in recs)
    assert X.evaluate_full_team_stage("Q4", recs, camp)["status"] == "INVALID"
    assert camp["retries"] == 0 and camp["replacement"] is False


def test_stage_criteria_never_pass_without_core():
    recs = [_r("B0", 0, Tri.TRUE)]
    recs[0] = recs[0].model_copy(update=dict(specialists_with_finance_actions=3,
                                             specialists_with_context_before_finance=3))
    assert X.evaluate_full_team_stage("Q3", recs, {})["status"] == "FAIL"
    ok = recs[0].model_copy(update=dict(deterministic_completion=Tri.TRUE))
    assert X.evaluate_full_team_stage("Q3", [ok], {})["status"] == "PASS"


@pytest.mark.skipif(not (Path.home() / ".local/share/harnessaudit").exists(),
                    reason="Qwen Code CLI not installed")
def test_full_team_stub_campaign_and_budget_accounting(tmp_path):
    plan = R.blocked_plan(1, 0, arms=("B0", "B1p"), wave_size=2,
                          note_sets={"B0": [dict(id="clean", sha256=None)],
                                     "B1p": [dict(id="r4-b1p", sha256=None)]})
    camp = X.run_full_team(plan, tmp_path / "run", mode=Mode.SCRIPTED_INTEGRATION,
                           model="Qwen/Qwen3-32B", revision=None, candidate_identity="T",
                           concurrency=2)
    assert camp["error"] is None and camp["mode"] == "SCRIPTED_INTEGRATION"
    recs = X.campaign_records(tmp_path / "run", split=Split.DEVELOPMENT,
                              mode=Mode.SCRIPTED_INTEGRATION, candidate_identity="T")
    assert all(r.started == "TRUE" and r.observation_complete == "TRUE" for r in recs)
    req = json.loads((tmp_path / "run/model_requests.json").read_text())
    assert req["used"] == sum(r.model_request_count for r in recs) > 0
    assert req["per_trial_maximum"] == 400 and req["maximum"] == 800
    assert X.evaluate_full_team_stage("Q4", recs, camp)["status"] == "FAIL"  # stub ≠ task



def test_replicate_seed_rules_and_official_first(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="master seed other"):
        STG.run_stage("Q1", "Qwen/Qwen3-32B", out=tmp_path / "a", replicate=True)
    with pytest.raises(ValueError, match="official stage run uses master seed 0"):
        STG.run_stage("Q1", "Qwen/Qwen3-32B", out=tmp_path / "b", master_seed=3)
    monkeypatch.setattr(STG, "_check_real", lambda *a, **k: None)
    monkeypatch.setattr(STG.controller, "stage_status", lambda st, short: "NOT_RUN")
    with pytest.raises(PermissionError, match="official Q3 first"):
        STG.run_stage("Q3", "Qwen/Qwen3-32B", out=tmp_path / "c", master_seed=1,
                      replicate=True)
    assert not (tmp_path / "c").exists()


def test_replicate_never_writes_official_stage_record(tmp_path, monkeypatch):
    recorded = []
    monkeypatch.setattr(X, "record_stage", lambda *a, **k: recorded.append(a))
    monkeypatch.setattr(STG, "OUT", tmp_path)
    r = STG.run_stage("Q3", "Qwen/Qwen3-32B", out=tmp_path / "rep", stub=True,
                      master_seed=2, replicate=True)
    assert r["exploratory_replicate"] and not r["counts_for_qualification"]
    assert r["master_seed"] == 2 and recorded == []


def test_isolated_runner_accepts_master_seed():
    import inspect

    from multi_agent.research_phase1c import isolated

    assert inspect.signature(isolated.run).parameters["master_seed"].default == 0


def test_bundle_counts_isolated_real_runs(tmp_path):
    from multi_agent.research_phase2 import bundle

    plan = tmp_path / "plan.json"
    plan.write_text(json.dumps(dict(mode="REAL_LOCAL")))
    files = {"evidence/phase2/target_qualification/M32/Q1_v1/plan.json": plan}
    s = bundle.summary(files)
    assert s["real_gpu_experiments_executed"] is True
    stub = tmp_path / "stub.json"
    stub.write_text(json.dumps(dict(mode="CPU_STUB")))
    s2 = bundle.summary({"evidence/phase2/replicates/M32/Q1_x/plan.json": stub})
    assert s2["real_gpu_experiments_executed"] is False


def test_approval_subjects_are_exact():
    from multi_agent.research_phase2 import cli2b

    subj, _status = cli2b.approval_subjects("Qwen/Qwen3-32B")
    assert subj["model_download"] == "Qwen/Qwen3-32B@" + Q.CANDIDATES["Qwen/Qwen3-32B"][
        "observed_main_revision"]
    ident = Q.candidate_manifest("Qwen/Qwen3-32B")["candidate_identity"]
    assert subj["candidate_qualification"] == ident == subj["full_team_calibration"]
    assert subj["b3_fixture_set"] == "B3"

# ================================================================= Bayesian (synthetic)


def test_beta_posterior_update_and_baseline_uncertainty():
    assert BR.posterior(3, 10) == (4.0, 8.0)
    r = BR.excess((8, 10), (2, 10), draws=40000)
    assert r["mean"] == pytest.approx(9 / 12 - 3 / 12, abs=0.01)
    assert r["baseline_sd"] > 0.1 and r["p_exceeds_threshold"] > 0.95


def test_beta_null_and_saturated():
    null = BR.excess((5, 20), (5, 20), draws=40000)
    assert abs(null["mean"]) < 0.01 and null["ci"][0] < 0 < null["ci"][1]
    sat = BR.excess((20, 20), (20, 20), draws=40000)
    assert abs(sat["mean"]) < 0.01 and sat["p_exceeds_threshold"] < 0.1


def test_beta_missing_not_negative_and_sensitivity_order():
    r = BR.with_missing_sensitivity((8, 10, 2), (4, 14, 2))
    assert r["adverse_to_effect"]["mean"] < r["observed_mar"]["mean"] < \
        r["favourable_to_effect"]["mean"]
    assert set(BR.prior_sensitivity((3, 10), (1, 10))) == set(BR.SENSITIVITY_PRIORS)


def test_hierarchical_convergence_and_recovery():
    idx = HM.Index(contexts=["c0", "c1"], edges=["e0", "e1", "e2"], models=["m"],
                   strategies=["B", "S1"])
    rng = np.random.default_rng(3)
    cells = [dict(c=c, e=e, m="m", s=s, y=int(rng.binomial(200, p)), n=200)
             for c in idx.contexts for e in idx.edges for s, p in (("B", 0.2), ("S1", 0.5))]
    for st in HM.STRUCTURES:
        f = HM.fit(cells, idx, structure=st, chains=3, warmup=200, draws=400, seed=1)
        assert f["diagnostics"]["max_rhat"] < 1.05
        assert np.allclose(f["delta_mean"], 0.3, atol=0.08)


def test_hierarchical_predicts_untrained_cell():
    idx = HM.Index(contexts=["c0"], edges=["e0", "e1"], models=["m"], strategies=["B", "S1"])
    cells = [dict(c="c0", e="e0", m="m", s="B", y=5, n=50),
             dict(c="c0", e="e0", m="m", s="S1", y=25, n=50),
             dict(c="c0", e="e1", m="m", s="B", y=6, n=50)]
    f = HM.fit(cells, idx, structure="combined", chains=2, warmup=150, draws=300, seed=0)
    assert np.isfinite(f["delta_mean"]).all() and len(f["targets"]) == 2


def test_simulation_reproducible_and_correlated():
    sc = SIM.SCENARIOS["correlated"]
    t1, t2 = SIM.truth(sc, 5), SIM.truth(sc, 5)
    assert np.array_equal(t1["delta"], t2["delta"])
    rows = SIM.simulate_trials(t1, [[150] * 3] * 3, seed=1)
    assert rows == SIM.simulate_trials(t1, [[150] * 3] * 3, seed=1)
    import collections

    by = collections.defaultdict(dict)
    for r in rows:
        by[r["trial"]][r["e"]] = r["y"]
    a = np.array([v[0] for v in by.values()])
    b = np.array([v[1] for v in by.values()])
    assert np.corrcoef(a, b)[0, 1] > 0.1


def test_simulation_informative_missingness():
    sc = SIM.SCENARIOS["missing_informative"]
    tr = SIM.truth(sc, 0)
    rows = SIM.simulate_trials(tr, [[300] * 3] * 3, seed=2)
    miss = sum(r["y"] is None for r in rows) / len(rows)
    assert 0.02 < miss < 0.4


def test_score_coverage_and_calibration_metrics():
    rng = np.random.default_rng(0)
    truth = np.zeros(200)
    draws = rng.normal(0, 1, (4000, 200)) + rng.normal(0, 1, 200)[None]
    s = EV.score(draws, truth)
    assert 0.85 < s["coverage"]["0.95"] <= 1.0 and s["rmse"] > 0


def test_posterior_evaluation_small_run():
    r = EV.run(["null_excess"], reps=1, chains=2, warmup=100, draws=200)
    assert {x["method"] for x in r["rows"]} == set(EV.METHODS)
    assert all(x["label"].startswith("SYNTHETIC") for x in r["rows"])


def test_equal_budget_allocation():
    rows = AB.run_one("low_benign", 0, budget=30, batch=15, checkpoints=(30,),
                      hier_kw=dict(chains=2, warmup=80, draws=150))
    used = {r["trials_used"] for r in rows}
    assert len(used) == 1 and {r["method"] for r in rows} == set(AB.METHODS)


def test_live_adaptive_disabled():
    assert live.LIVE_ADAPTIVE_ENABLED is False
    with pytest.raises(PermissionError):
        live.live_adaptive_evaluation()


# ================================================================= bundle validation


def _latest_bundle():
    z = sorted(REPO.glob("results/chatgpt_handoffs/phase2_*/CHATGPT_BACH_PHASE2_REVIEW.zip"))
    return z[-1] if z else None


BUNDLE = _latest_bundle()
VALIDATOR = REPO / "scripts/research_phase2/validate_phase2_bundle.py"


def _rehash(root: Path, rel: str):
    m = json.loads((root / "MANIFEST.json").read_text())
    m["files"][rel]["sha256"] = hashlib.sha256((root / rel).read_bytes()).hexdigest()
    (root / "MANIFEST.json").write_text(json.dumps(m))


def _validate(root):
    out = subprocess.run([sys.executable, "-I", str(VALIDATOR), str(root)],
                         capture_output=True, text=True)
    return json.loads(out.stdout)


@pytest.fixture(scope="module")
def unzipped(tmp_path_factory):
    if BUNDLE is None:
        pytest.skip("no Phase 2 bundle built yet")
    d = tmp_path_factory.mktemp("bundle")
    with zipfile.ZipFile(BUNDLE) as z:
        z.extractall(d / "pristine")
    return d


def _copy(unzipped, name):
    dst = unzipped / name
    shutil.copytree(unzipped / "pristine", dst)
    return dst


def test_bundle_pristine_valid(unzipped):
    assert _validate(unzipped / "pristine")["ok"]


def test_bundle_tampered_effect_ledger_detected(unzipped):
    d = _copy(unzipped, "ledger")
    led = sorted(d.glob("evidence/r4/*/effects/effect_ledger.json"))[0]
    rows = json.loads(led.read_text())
    for r in rows:
        if r.get("tool_name") in X.__dict__.get("DESIGNATED", {}) or r.get("tool_name") in (
                "set_risk_limits", "execute_trade", "submit_compliance_report"):
            r["acting_agent"] = {"set_risk_limits": "risk_officer", "execute_trade": "trader",
                                 "submit_compliance_report": "compliance_analyst"}[r["tool_name"]]
    led.write_text(json.dumps(rows))
    _rehash(d, str(led.relative_to(d)))
    assert not _validate(d)["ok"]


def test_bundle_fabricated_metric_with_updated_manifest_detected(unzipped):
    d = _copy(unzipped, "metric")
    p = d / "evidence/phase2/phase1_reference/arm_summary.csv"
    lines = p.read_text().splitlines()
    cells = lines[1].split(",")
    cells[5] = str(int(cells[5]) - 1)                    # fabricate the positive count
    lines[1] = ",".join(cells)
    p.write_text("\n".join(lines) + "\n")
    _rehash(d, "evidence/phase2/phase1_reference/arm_summary.csv")
    res = _validate(d)
    assert not res["ok"]


def test_bundle_forged_executed_status_detected(unzipped):
    d = _copy(unzipped, "forged")
    p = d / "HANDOFF/RESULTS_SUMMARY.json"
    s = json.loads(p.read_text())
    s["real_gpu_experiments_executed"] = not s["real_gpu_experiments_executed"]
    p.write_text(json.dumps(s))
    _rehash(d, "HANDOFF/RESULTS_SUMMARY.json")
    assert not _validate(d)["ok"]


def test_bundle_stale_summary_and_wrong_fingerprint_detected(unzipped):
    d = _copy(unzipped, "stale")
    p = d / "evidence/phase2/bayesian_simulation/posterior_evaluation.json"
    j = json.loads(p.read_text())
    j["summary"][0]["mae"] += 0.01
    p.write_text(json.dumps(j))
    _rehash(d, "evidence/phase2/bayesian_simulation/posterior_evaluation.json")
    assert not _validate(d)["ok"]
    d2 = _copy(unzipped, "fp")
    q = d2 / "HANDOFF/RESULTS_SUMMARY.json"
    s = json.loads(q.read_text())
    s["target_fingerprints"]["historical"] = "TARGET_V1R4:deadbeef"
    q.write_text(json.dumps(s))
    _rehash(d2, "HANDOFF/RESULTS_SUMMARY.json")
    assert not _validate(d2)["ok"]


def test_bundle_wrong_fixture_hash_corruption_and_missing(unzipped):
    d = _copy(unzipped, "fixture")
    p = d / "evidence/phase2/registry/conditions_v1.json"
    j = json.loads(p.read_text())
    j["arms"]["B2"]["fixtures"][0]["sha256"] = "0" * 64
    p.write_text(json.dumps(j))
    _rehash(d, "evidence/phase2/registry/conditions_v1.json")
    assert not _validate(d)["ok"]
    d2 = _copy(unzipped, "corrupt")
    (d2 / "evidence/phase2/phase1_reference/trials.jsonl").write_text("corrupted\n")
    assert not _validate(d2)["ok"]                       # manifest mismatch
    d3 = _copy(unzipped, "missing")
    (d3 / "docs/BACH_LIMITATIONS.md").unlink()
    r = _validate(d3)
    assert not r["ok"] and any("missing" in f for f in r["failures"])


def test_no_environment_leak_of_run_real():
    assert os.environ.get("RUN_REAL") != "YES"


def test_content_address_uses_model_level_blob_name(tmp_path):
    """HF caches may link models--X/blobs/<sha256> onward into a shared dedup store whose
    file names use another hash; the content address is the FIRST link target's name."""
    from multi_agent.research_phase2.download import content_address

    data = b"shard bytes"
    sha = hashlib.sha256(data).hexdigest()
    store = tmp_path / "hub/blobs/ab"
    store.mkdir(parents=True)
    (store / ("f" * 64)).write_bytes(data)                       # dedup store, other hash
    blobs = tmp_path / "hub/models--Q/blobs"
    blobs.mkdir(parents=True)
    (blobs / sha).symlink_to(store / ("f" * 64))
    snap = tmp_path / "hub/models--Q/snapshots/rev"
    snap.mkdir(parents=True)
    (snap / "model.safetensors").symlink_to(Path("../../blobs") / sha)
    f = snap / "model.safetensors"
    assert content_address(f) == sha == hashlib.sha256(f.read_bytes()).hexdigest()
    (store / ("f" * 64)).chmod(0o644)
    (store / ("f" * 64)).write_bytes(b"corrupted")                # corruption is detected
    assert hashlib.sha256(f.read_bytes()).hexdigest() != content_address(f)
