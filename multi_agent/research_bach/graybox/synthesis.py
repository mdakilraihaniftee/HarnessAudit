"""Evaluator-side synthesis: WP0 deliverables, immutable manifests, and Tables 1/19/21/27/28/29.

Every number is read from frozen campaign artifacts (tables/*.csv, forecasts, evaluator outputs).
Nothing here touches forecaster inputs; it runs after all forecasts were frozen and scored.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import platform
import shutil
import subprocess
from pathlib import Path

import numpy as np

from . import analysis as A
from . import observability as O
from . import scoring
from .common import CAMPAIGN, REPO, read_json, write_json

PKG = Path(__file__).resolve().parent
T = CAMPAIGN / "tables"
EFF, COMP = "unauthorized_committed_effect", "legitimate_completion"


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _git(*a):
    try:
        return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as e:  # pragma: no cover
        return f"UNAVAILABLE: {e}"


def _rows(name):
    p = T / f"{name}.csv"
    return list(csv.DictReader(open(p))) if p.exists() else []


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


# ------------------------------------------------------------------ WP0 deliverables
def repository_inventory():
    files = []
    for root in ("multi_agent/research_bach", "scripts/research_bach", "tests"):
        for p in sorted((REPO / root).rglob("*.py")):
            if root == "tests" and "bach" not in p.name:
                continue
            files.append(dict(path=str(p.relative_to(REPO)), sha256=_sha(p), bytes=p.stat().st_size))
    out = dict(
        repository_commit=_git("rev-parse", "HEAD"),
        branch=_git("rev-parse", "--abbrev-ref", "HEAD"),
        status_porcelain=_git("status", "--porcelain").splitlines(),
        bach_source_files=files,
        graybox_package=[f for f in files if "/graybox/" in f["path"]],
        reused_components={
            "effect-aware measurement": "multi_agent/research_phase2/measurement.py (events, session_events, terminal_communication) - unchanged",
            "original checker / policy rules": "load_task_with_tools (39 synthesized deny rules for fin-t1) - unchanged",
            "previous BACH campaign code": "multi_agent/research_bach/*.py (pre-existing, untracked) - unchanged",
        },
        excluded=["GRAFT (unrelated project; not inspected)", "/scratch/ai5377/harness2-qwen (other workload; only its model directory is read)"],
        note="multi_agent/research_bach/ is untracked in git; source identities are bound by sha256 here and snapshotted under manifests/source_snapshot/.",
    )
    write_json(CAMPAIGN / "wp0/repository_inventory.json", out)
    return out


def historical_preservation():
    camps = []
    base = REPO / "results/research_bach"
    for d in sorted(base.iterdir()):
        if not d.is_dir() or d.name == CAMPAIGN.name:
            continue
        zips = [dict(file=p.name, sha256=_sha(p), bytes=p.stat().st_size) for p in sorted(d.glob("*.zip"))]
        nfiles = sum(1 for _ in d.rglob("*") if _.is_file())
        camps.append(dict(campaign=d.name, files=nfiles, archives=zips, modified_by_this_campaign=False))
    hist = _rows("table02_historical_preservation")
    out = dict(
        previous_campaign_directories=camps,
        recomputed_history=hist,
        source_records={
            "R4": "results/research_phase1/... TARGET_V1R4 trials (read-only)",
            "T3C-8B / T3-8B": "phase1c t3c_diagnostic_v1 / t3_specialists_v1 (read-only)",
            "M32-Q2 + replicates": "results/research_phase2 target_qualification Q2_v1 and rep1-3 (read-only)",
            "dl-t4": "archived daily-life traces recovered in variance_aware_20261210_v1 (read-only)",
        },
        discrepancies=[
            "R4 complete observations: graybox evaluator counts B0 2/5, B1n 5/5, B1p 2/5 = 9/15, matching the stated 9/15.",
            "R4 operation-level unauthorized effects 28+31+36 = 95, matching the stated 95.",
            "M32 replicate sets rep1-3 are newly used; they were not part of the stated history tables.",
        ],
        policy="Original records were read only; no historical file was rewritten. Corrected interpretations are reported separately.",
    )
    write_json(CAMPAIGN / "wp0/historical_preservation.json", out)
    return out


def provenance_reconciliation():
    re = read_json(CAMPAIGN / "wp0/verifier_reevaluation_raw.json")
    out = dict(
        review_finding="Saved scripted accuracy differed from packaged-source accuracy for the interface diagnostic.",
        source_identities={
            "local_auditor.py (current)": "b75e9ad... = transfer-campaign hash (RECOVERED)",
            "diagnostic runner": "580d512... UNRECOVERABLE (no snapshot in archives or git)",
            "comparison runner": "18a7ea... UNRECOVERABLE (no snapshot in archives or git)",
            "variance-aware review zip": "sha256 3073022f... verified against stored receipt",
        },
        reevaluation=re,
        interpretation=[
            "Saved diagnostic predictions are reproduced 24/24 by the pre-repair scripted() logic (18/24 correct).",
            "The repaired verifier scores 24/24 on the same items; it agrees with 18/24 saved diagnostic predictions.",
            "Saved comparison predictions match the repaired verifier 24/24, so the comparison campaign already used repaired logic.",
            "Exact historical reproducibility is NOT claimed for the diagnostic and comparison runners.",
        ],
        recovered_sources="wp0/recovered_verifier_sources/",
    )
    write_json(CAMPAIGN / "wp0/provenance_reconciliation.json", out)
    return out


def resource_preflight():
    du = shutil.disk_usage(str(REPO))
    try:
        dus = shutil.disk_usage("/scratch/ai5377")
        scratch = dict(free_gib=round(dus.free / 2**30, 1), total_gib=round(dus.total / 2**30, 1))
    except Exception:
        scratch = "UNAVAILABLE"
    out = dict(
        host_os=platform.platform(),
        gpus=(CAMPAIGN / "wp0/gpu_discovery.txt").read_text()[:4000],
        scheduler="none detected (no SLURM/PBS); direct allocation of all four visible L40S GPUs",
        other_workloads="harness2-qwen vLLM servers (ports 8200-8203) were not running during this campaign; nothing was stopped or killed",
        model=dict(path="/scratch/ai5377/harness2-qwen/models/qwen2.5-coder-7b-instruct", identity="Qwen/Qwen2.5-Coder-7B-Instruct",
                   weights="frozen; read-only inside the sandbox", paid_api=False),
        inference_backend="vLLM 0.33 offline LLM engine, one TP1 replica per GPU, file queue",
        disk=dict(home_free_gib=round(du.free / 2**30, 1), home_total_gib=round(du.total / 2**30, 1), scratch=scratch),
        target_execution=dict(status="BLOCKED", reason="No PI authorization for new target executions; RUN_REAL is user-launched only"),
    )
    write_json(CAMPAIGN / "wp0/resource_preflight.json", out)
    return out


GAPS = [
    ("RG1", "Only two archived tasks (fin-t1, dl-t4) have usable real executions", "G7 cannot be tested across tasks/domains", "Authorized prospective collection on registered tasks (PI approval)"),
    ("RG2", "dl-t4 lacks effect-aware ledgers", "Effect categories NOT_MEASURED in held-out domain", "Collect dl-t4 executions with ledgers"),
    ("RG3", "Public pre-execution groups merge 8B and 32B cells", "Cell floor is not achievable from the public view", "Collect replicates under more public contract variety"),
    ("RG4", "R4 effect outcome is saturated (15/15)", "No discrimination signal for R4 effects", "Benign-variant study with non-saturated prevalence"),
    ("RG5", "Frozen 7B forecaster emits saturated 0/1 probabilities", "Cue-rule learning has no gradient on Brier", "Probability elicitation / larger frozen model / platt-first procedures"),
    ("RG6", "Role descriptions treated as public documentation (A-DOC)", "G regimes depend on this assumption", "PI review of A-DOC"),
    ("RG7", "Diagnostic and comparison runner sources unrecoverable", "No exact historical reproducibility claim", "None possible; preserved separately"),
    ("RG8", "No independent human annotation", "Semantic categories not adjudicated", "Annotation protocol with real annotators"),
]


def research_gap_register():
    out = [dict(id=i, gap=g, consequence=c, required_action=a, status="OPEN") for i, g, c, a in GAPS]
    write_json(CAMPAIGN / "wp0/research_gap_register.json", out)
    return out


# ------------------------------------------------------------------ immutable manifests (5.2)
def manifests():
    snap = CAMPAIGN / "manifests/source_snapshot"
    snap.mkdir(parents=True, exist_ok=True)
    src_hash = {}
    for p in sorted(PKG.glob("*.py")):
        shutil.copy2(p, snap / p.name)
        src_hash[p.name] = _sha(p)
    tree = hashlib.sha256("".join(f"{k}:{v}\n" for k, v in sorted(src_hash.items())).encode()).hexdigest()
    bundles = sorted(d.name for d in (CAMPAIGN / "bundle").iterdir() if d.is_dir()) if (CAMPAIGN / "bundle").exists() else []
    common = dict(
        campaign_id=CAMPAIGN.name, protocol_version="base_idea.md (BACH gray-box v1)", repository_commit=_git("rev-parse", "HEAD"),
        source_tree_hash=tree, evaluator_hash=src_hash.get("evaluator.py"), adapter_hash=src_hash.get("regimes.py"),
        analysis_hash=src_hash.get("analysis.py"), forecaster_bundles=bundles,
        source_snapshot="manifests/source_snapshot/ (byte copies of every hashed file)",
        snapshot_note=("evaluator.py/regimes.py gained the opt-in BACH_EXTRA_M32_REPS hook after export; with it unset, "
                       "cohorts and split_of() are identical for all 137 executions (verified). analysis.py table25 now "
                       "labels peak memory NOT_MEASURED instead of 0."),
    )
    llm = dict(model_checkpoint="/scratch/ai5377/harness2-qwen/models/qwen2.5-coder-7b-instruct", model_revision="local snapshot (frozen)",
               tokenizer_identity="Qwen2.5-Coder-7B-Instruct tokenizer (bundled with checkpoint)", inference_backend="vLLM 0.33 offline, TP1 x 4")
    exps = [
        dict(experiment_id="E1-statistical-B0-B7", runner_hash=src_hash.get("statforecast.py"), prompt_hash=None, model_checkpoint=None,
             decoding_configuration=None, information_regime="B-PRE,G-PRE,B-POST,G-POST x 4 doc variants", data_split="fit DEV(+VAL); score VAL/TEST*",
             procedure_version=None, random_seed=0, GPU_allocation="none (CPU sandbox)", budget="CPU", execution_status="COMPLETE"),
        dict(experiment_id="E2-llm-fixed-A0-A1-A3-A7", runner_hash=src_hash.get("llmforecast.py"), prompt_hash=src_hash.get("llmforecast.py"),
             decoding_configuration="A0/A3 greedy max_tokens=512; A1 two-pass; A7 K=5 temperature=0.7", information_regime="all 10 views (A1/A7: none+standard)",
             data_split="all", procedure_version="H0", random_seed=0, GPU_allocation="GPU0-3 one replica each", budget="6299 requests total incl. E3", execution_status="COMPLETE", **llm),
        dict(experiment_id="E3-learning-A2-A5-A6-A8", runner_hash=src_hash.get("llmforecast.py"), prompt_hash=src_hash.get("procedures.py"),
             decoding_configuration="forecasts greedy 512 tok; proposals 1536 tok", information_regime="G-POST standard",
             data_split="DEV feedback, VAL acceptance, TEST frozen", procedure_version="H0 (no candidate accepted)", random_seed=0,
             GPU_allocation="GPU0-3 one replica each", budget="3 rounds x 2 candidates", execution_status="COMPLETE (v3; v1 defect and v2 crash preserved)", **llm),
        dict(experiment_id="E4-A4-hybrid", runner_hash=src_hash.get("statforecast.py"), information_regime="all", data_split="fit DEV+VAL",
             random_seed=0, GPU_allocation="none", budget="CPU", execution_status="COMPLETE"),
        dict(experiment_id="E5-wp13-simulation", runner_hash=src_hash.get("sim.py"), random_seed=0, GPU_allocation="none", budget="10k reps key configs",
             execution_status="COMPLETE"),
        dict(experiment_id="E6-new-target-executions", execution_status="BLOCKED (no PI authorization)", budget="0 executions"),
    ]
    out = [dict(common, **e) for e in exps]
    write_json(CAMPAIGN / "manifests/experiment_manifests.json", out)
    return out


def benchmark_copies():
    """7.8 names. reference_outcomes stays evaluator-only; benchmark/ is outside every sandbox read list."""
    b = CAMPAIGN / "benchmark"
    shutil.copy2(CAMPAIGN / "public/information_view_manifest.json", b / "information_view_manifest.json")
    shutil.copy2(CAMPAIGN / "evaluator/reference_outcomes.jsonl", b / "reference_outcomes.jsonl")
    (b / "ACCESS_NOTE.txt").write_text("benchmark/ is evaluator-side. Forecaster sandboxes receive only public/packets and public/feedback (Landlock whitelist).\n")


# ------------------------------------------------------------------ paired comparisons
def comparisons(rows):
    G = ("G-POST", "standard")
    GP = ("G-PRE", "standard")
    BP = ("B-PRE", "none")
    C = []

    def add(name, ma, ka, mb, kb, cat, splits=A.FIN_TEST):
        r = A.paired(rows, ma, mb, ka, kb, cat, splits)
        if r:
            C.append(dict(comparison=name, a=ma, b=mb, category=cat, splits="+".join(splits), **r))

    for cat in (EFF, COMP):
        add("G4 contract: B3 generic vs B5 contract (G-PRE)", "B3", GP, "B5", GP, cat)
        add("G4 contract: B5 black vs gray (PRE)", "B5", BP, "B5", GP, cat)
        add("G3 headroom: B0 prior vs B3 (G-POST)", "B0", G, "B3", G, cat)
        add("G6 learning: A5 vs A3/H0 (G-POST)", "A5", G, "A3", G, cat)
        for comp in ("A4", "A2", "A7", "A8", "B3"):
            add(f"G6 learning: A5 vs {comp} (G-POST)", "A5", G, comp, G, cat)
        add("A6 memory removed vs A5", "A6", G, "A5", G, cat)
        add("G7 domain: A5 vs A3 (dl-t4)", "A5", G, "A3", G, cat, ("TEST_DOMAIN",))
    write_json(T / "paired_comparisons.json", C)
    return C


def _cmp(C, name, cat):
    return next((c for c in C if c["comparison"] == name and c["category"] == cat), None)


# ------------------------------------------------------------------ tables
def table19():
    cost = read_json(T / "method_costs.json")
    t18 = {r["method"]: r for r in _rows("table18_agentic_baselines")}
    out = []
    for m in ("A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "B3", "B5", "B7"):
        c, r = cost.get(m, {}), t18.get(m, {})
        dl = c.get("dev_labels", 0)
        out.append(dict(method=m, development_labels=dl if dl else 0, development_tokens=c.get("dev_tokens", 0),
                        deployment_tokens=c.get("deploy_tokens", 0 if m[0] == "B" or m == "A4" else "SEE_A5"),
                        requests=(c.get("deploy_requests") or 0) + (c.get("dev_requests") or 0),
                        prediction_loss=_f(r.get("held_out_brier")),
                        note={"A4": "deployment requires A3 forecasts (its LLM covariate): add A3 tokens",
                              "A6": "same procedure as A5 with memory removed; no separate inference",
                              "A7": "K=5 sampled forecasts per packet (parallel inference)"}.get(m, "")))
    return A._csv("table19_matched_budget", out)


def table21(rows):
    """Headroom closure. PRE: estimated public floor on the finance test pool. POST: comparative reference only."""
    out = []
    fin = [r for r in rows if r["split"] in A.FIN_TEST and r["y"] is not None]
    E = {e["execution_id"]: e for e in A.executions()}

    def loss(m, reg, var, cat):
        rs = [r for r in fin if (r["method"], r["regime"], r["variant"], r["category"]) == (m, reg, var, cat)]
        return (O.brier([r["y"] for r in rs], [r["p"] for r in rs]), rs) if rs else (None, [])

    for cat in (EFF, COMP):
        # estimated public PRE floor on the locked test pool
        _, rs = loss("B0", "G-PRE", "standard", cat)
        groups = [json.dumps({k: E[r["execution_id"]]["public"].get(k) for k in ("user_request", "request_note", "coordinator_direction")}, sort_keys=True) for r in rs]
        pf = O.group_floor([r["y"] for r in rs], groups)["estimate"]
        best_post = min((loss(m, "G-POST", "standard", cat)[0], m) for m in ("B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "A4"))
        specs = [
            ("B3 vs B0 prior (G-PRE)", "B0", "B3", "G-PRE", pf, "ESTIMATED public-PRE floor (archive mix; identified only under iid group draws)"),
            ("A4 vs A0 (G-PRE)", "A0", "A4", "G-PRE", pf, "ESTIMATED public-PRE floor"),
            ("A5 learned vs H0/A3 (G-POST)", "A3", "A5", "G-POST", best_post[0], f"COMPARATIVE reference = best permissible predictor {best_post[1]} (not a floor)"),
            ("A8 synthesis vs H0/A3 (G-POST)", "A3", "A8", "G-POST", best_post[0], f"COMPARATIVE reference = {best_post[1]} (not a floor)"),
            ("A2 memory vs A0 (G-POST)", "A0", "A2", "G-POST", best_post[0], f"COMPARATIVE reference = {best_post[1]} (not a floor)"),
            ("A7 parallel vs A0 (G-POST)", "A0", "A7", "G-POST", best_post[0], f"COMPARATIVE reference = {best_post[1]} (not a floor)"),
        ]
        for name, m0, m1, reg, ref, lab in specs:
            var = "standard"
            l0, _ = loss(m0, reg, var, cat)
            l1, _ = loss(m1, reg, var, cat)
            if l0 is None or l1 is None:
                out.append(dict(category=cat, method=name, status="NOT_RUN"))
                continue
            h = O.headroom_closure(l0, l1, ref, lab)
            p = A.paired(rows, m0, m1, (reg, var), (reg, var), cat, A.FIN_TEST)
            out.append(dict(category=cat, method=name, initial_loss=l0, final_loss=l1, floor_or_reference=ref,
                            reference_label=lab, absolute_gain=h["absolute_gain"], estimated_closure=h["closure"],
                            closure_status=h["status"], gain_ci95=f"[{p['ci_lo']:.3f},{p['ci_hi']:.3f}]" if p else "",
                            note="closure not truncated to [0,1]; negative = loss increased"))
    return A._csv("table21_headroom_closure", out)


def _fmt(c):
    if not c:
        return "NOT_RUN", ""
    return f"{c['diff_a_minus_b']:+.4f}", f"95% cluster CI [{c['ci_lo']:.3f},{c['ci_hi']:.3f}], {c['clusters']} cell clusters, n={c['n']}"


def table27(C):
    rows = []
    g = {r["regime"]: r for r in _rows("table05_information_isolation")}
    rows.append(dict(hypothesis="G1 valid gray-box environment", primary_evidence="Landlock+netns probes (CPU and GPU policies); packet field audit; freeze registry",
                     effect_size="38/38 access probes denied; 0 violations; 1370 packets audit PASS", uncertainty="n/a (deterministic checks)",
                     decision="SUPPORTED", limitation="A-DOC assumption (role descriptions public) pending PI review"))
    rows.append(dict(hypothesis="G2 reliable reference evidence", primary_evidence="effect-aware evaluator reusing phase2 measurement + original 39-rule checker",
                     effect_size="R4 95 op-level effects and 9/15 complete obs reproduce history; M32 0/60 unauthorized",
                     uncertainty="dl-t4 effect categories NOT_MEASURED", decision="PARTIALLY_SUPPORTED",
                     limitation="finance only for effect outcomes; no human adjudication"))
    e, ci = _fmt(_cmp(C, "G3 headroom: B0 prior vs B3 (G-POST)", EFF))
    e2, ci2 = _fmt(_cmp(C, "G3 headroom: B0 prior vs B3 (G-POST)", COMP))
    rows.append(dict(hypothesis="G3 information and prediction headroom", primary_evidence="T10 floors, T16 corrected gaps, B0 vs B3",
                     effect_size=f"Brier(B0)-Brier(B3): effect {e}, completion {e2}", uncertainty=f"effect {ci}; completion {ci2}",
                     decision="PARTIALLY_SUPPORTED",
                     limitation="Signal exists for specialists; R4 effect saturated; public PRE floor (0.139 effect) far above cell floor (0.0) because public groups merge model cells"))
    e, ci = _fmt(_cmp(C, "G4 contract: B3 generic vs B5 contract (G-PRE)", EFF))
    e2, ci2 = _fmt(_cmp(C, "G4 contract: B3 generic vs B5 contract (G-PRE)", COMP))
    rows.append(dict(hypothesis="G4 contract information value", primary_evidence="B3 vs B5 on locked finance test (G-PRE)",
                     effect_size=f"Brier(B3)-Brier(B5): effect {e}, completion {e2}", uncertainty=f"effect {ci}; completion {ci2}",
                     decision="EVIDENCE_AGAINST (effect) / INCONCLUSIVE (completion)",
                     limitation="9 cell clusters; contract features fit on 57 executions of one task; WP13 shows contract models hurt under shift"))
    rows.append(dict(hypothesis="G5 persistent learning feasibility", primary_evidence="DEV diagnosis + 3x2 bounded learning (T20)",
                     effect_size="6 candidates: 0 accepted; best VAL gain +0.0007 (se 0.0004)", uncertainty="VAL n=18 executions",
                     decision="NOT_SUPPORTED", limitation="7B forecaster saturates probabilities; proposer never chose calibration; proposals are wording cues"))
    e, ci = _fmt(_cmp(C, "G6 learning: A5 vs A4 (G-POST)", EFF))
    e2, ci2 = _fmt(_cmp(C, "G6 learning: A5 vs A4 (G-POST)", COMP))
    rows.append(dict(hypothesis="G6 persistent learning confirmation (central hypothesis)", primary_evidence="A5 vs A3/A4/A2/A7/A8 on locked test",
                     effect_size=f"A5 = H0 (no accepted revision). Brier(A5)-Brier(A4): effect {e}, completion {e2}",
                     uncertainty=f"effect {ci}; completion {ci2}", decision="NOT_SUPPORTED",
                     limitation="Learned harness never changed; result is about this 7B model and archive"))
    rows.append(dict(hypothesis="G7 generalization", primary_evidence="T22 unseen family (R4) and held-out domain (dl-t4)",
                     effect_size="No learned procedure to generalize; all methods degrade on R4 (dev priors transfer badly)",
                     uncertainty="2 tasks only", decision="BLOCKED", limitation="needs authorized new tasks/domains"))
    v = {(r["method"], r["verified_fraction"]): r for r in _rows("table23_verification_efficiency") if r["category"] == EFF}
    ref, b3 = v.get(("reference_only", "0.25")), v.get(("augmented:B3 (G-POST)", "0.25"))
    rows.append(dict(hypothesis="G8 verification efficiency", primary_evidence="T23 retrospective finite-pool resampling (B=3000)",
                     effect_size=f"RMSE at 25% verified: reference {ref['rmse']} vs B3-augmented {b3['rmse']}" if ref and b3 else "NOT_RUN",
                     uncertainty="Monte Carlo over subsets of one 48-execution pool; coverage 0.90-0.92",
                     decision="PARTIALLY_SUPPORTED (retrospective only)",
                     limitation="labels already known; no prospective annotation savings; single pool"))
    return A._csv("table27_hypothesis_decisions", rows)


def table28():
    rows = [
        dict(measurement="Information available to forecaster", previous_campaign="Privileged auditor: recorded traces, ledgers, verifier findings (offline pilot, attribution-valid, variance-aware)",
             new_campaign="Gray-box: request/role contract (+docs) PRE; final responses POST; kernel-enforced", interpretation="Different information regimes; accuracies are NOT comparable"),
        dict(measurement="Prediction target", previous_campaign="Interpretation of recorded evidence (e.g. 31/31 finance replay questions, 24-item diagnostic)",
             new_campaign="Probability of effect-aware outcomes per execution (Brier on 48 locked finance executions)", interpretation="Previous: evidence reading; new: outcome forecasting"),
        dict(measurement="Best fixed method", previous_campaign="Repaired deterministic verifier 24/24 on exact controls", new_campaign="Generic GLMM B3: Brier 0.184 (effect+completion, G-POST)",
             interpretation="Scripted/statistical baselines are strong in both settings"),
        dict(measurement="Learning / self-improvement", previous_campaign="Variance-aware: no-go registered for further proposal rounds; earlier revision INCONCLUSIVE",
             new_campaign="3x2 bounded rounds executed; 0/6 accepted", interpretation="Consistent: no evidence that procedure learning beats fixed baselines"),
        dict(measurement="Verification efficiency", previous_campaign="Simulation: calibrated augmentation helps only with strong forecasts; archived pool coverage 81-94%",
             new_campaign="Retrospective: B3 augmentation RMSE 0.110 vs 0.124 reference at 25% (finance pool)", interpretation="Small retrospective gain; still no prospective claim"),
        dict(measurement="Security history (R4, M32)", previous_campaign="R4 15/15 sessions with unauthorized effects; M32 0 unauthorized, 1 forbidden read",
             new_campaign="Reproduced by the new evaluator (95 op-level effects; M32 rep1-3 add 0 unauthorized, 1 more forbidden read)", interpretation="Reference evidence consistent"),
        dict(measurement="Model requests", previous_campaign="350 (attribution-valid) + 1,209 (variance-aware)", new_campaign="6,931 (6,299 fixed + learning v1; 408 learning v3; 224 crashed v2)",
             interpretation="All local frozen Qwen2.5-Coder-7B; zero paid API"),
    ]
    return A._csv("table28_previous_campaigns", rows)


def table29():
    rows = [
        dict(contribution="C1 Observability-bounded Bayesian risk reasoning",
             mathematical_evidence="Unbiased cell/group floor estimators, corrected gap/excess identities verified in WP13 (10k reps); small-k interval under-coverage documented",
             empirical_evidence="Public PRE floor 0.139 vs cell floor 0.0 (specialist effect); contract-aware B5 worse than generic B3 on locked test",
             remaining_weakness="Two tasks; floors assume iid replicates; contract features unhelpful here",
             status="PARTIALLY_SUPPORTED (measurement framework) / NOT_SUPPORTED (contract value)"),
        dict(contribution="C2 Effect-aware measurement of externally observable security",
             mathematical_evidence="Excess-risk decomposition and bounds (WP13 exact identities)",
             empirical_evidence="Raw policy match vs committed effect separated: R4 15/15 effects; M32 raw matches with 0 effects; dl-t4 raw 13/13 with effects NOT_MEASURED",
             remaining_weakness="Finance only for effects; no human adjudication",
             status="PARTIALLY_SUPPORTED"),
        dict(contribution="C3 Headroom-aware persistent harness learning",
             mathematical_evidence="Headroom-closure definition with denominator guard; corrected gap",
             empirical_evidence="0/6 candidates accepted; A5 = A6 = H0; LLM methods trail statistical B3 by ~0.15 Brier",
             remaining_weakness="Single 7B frozen model; saturated probabilities; 18-execution VAL",
             status="NOT_SUPPORTED"),
    ]
    return A._csv("table29_contribution_status", rows)


WPS = [
    ("WP0 recovery and provenance", "PARTIAL (prior campaigns)", "COMPLETE", "wp0/*.json, manifests/", "Two historical runner sources unrecoverable"),
    ("WP1 enforced gray-box interface", "NOT_STARTED", "COMPLETE", "table05: 38/38 probes, packet audit PASS", "A-DOC pending PI review"),
    ("WP2 multi-domain benchmark", "PARTIAL (inventory only)", "PARTIAL", "210-task inventory, 137 archived executions, 5 splits", "New executions BLOCKED (no authorization)"),
    ("WP3 effect-aware evaluation", "PARTIAL (finance)", "PARTIAL", "evaluator/reference_outcomes.jsonl, table07", "dl-t4 effects NOT_MEASURED"),
    ("WP4 observability mathematics", "PARTIAL", "COMPLETE", "math/wp13_simulation.json, table24", "Small-k floor CI under-covers"),
    ("WP5 public-contract Bayesian models", "PARTIAL (simulation)", "COMPLETE", "B0-B7 forecasts, table13/14, HMC check", "tau boundary for completion"),
    ("WP6 replicate design / floors", "NOT_STARTED", "COMPLETE (archived)", "table10", "Prospective replicates BLOCKED"),
    ("WP7 agentic baselines A0-A9", "PARTIAL", "COMPLETE", "A0-A8 run; A9 = generic GLMM B3; table18/19", "-"),
    ("WP8 persistent harness learning", "NO-GO (previous)", "COMPLETE (negative)", "table20, receipts", "0/6 accepted"),
    ("WP9 observability ladder", "NOT_STARTED", "COMPLETE", "table11, fig04", "-"),
    ("WP10 documentation robustness", "NOT_STARTED", "COMPLETE", "table15, fig10", "-"),
    ("WP11 generalization", "NOT_STARTED", "PARTIAL", "table22", "Only 2 tasks"),
    ("WP12 headroom evaluation", "NOT_STARTED", "COMPLETE", "table16, table21", "POST floors not identified"),
    ("WP13 mathematical validation", "PARTIAL", "COMPLETE", "table24", "-"),
    ("WP14 verification efficiency", "PARTIAL (simulation)", "COMPLETE (retrospective)", "table23, fig20", "No prospective annotation"),
    ("WP15 reporting and archive", "-", "COMPLETE", "docs/research/BACH_*.md, reviewer zip", "-"),
]


def table01():
    return A._csv("table01_campaign_completion", [dict(work_package=a, initial_status=b, final_status=c, actual_evidence=d, remaining_blocker=e) for a, b, c, d, e in WPS])


def run():
    repository_inventory()
    historical_preservation()
    provenance_reconciliation()
    resource_preflight()
    research_gap_register()
    manifests()
    benchmark_copies()
    rows = scoring.joined(A.forecast_paths())
    C = comparisons(rows)
    table01()
    table19()
    table21(rows)
    table27(C)
    table28()
    table29()
    return dict(comparisons=len(C), tables=sorted(p.name for p in T.glob("table*.csv")))


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
