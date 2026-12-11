"""Synthesis tables (1-5, 25, 26, 28, 34-36), gate/decision register and completion register."""

from __future__ import annotations

import csv
import json
from collections import defaultdict

import numpy as np

from .common import OUT, SRC, rjson, rjsonl, wcsv, wjson


def T(name):
    p = OUT / f"tables/{name}.csv"
    return list(csv.DictReader(open(p))) if p.exists() else []


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def brier(table, method, pop, outcome, regime="zero", post=True):
    for r in table:
        if (r["method"] == method and r["population"] == pop and r["outcome"] == outcome and r["label_regime"] == regime
                and r["view"].split("/")[0].endswith("POST" if post else "PRE")):
            return f(r["brier"]), r.get("brier_ci_lo"), r.get("brier_ci_hi"), r.get("n")
    return None, None, None, None


def t02_t05():
    h = rjson(OUT / "wp1/historical_reproduction.json", {})
    rows = []
    for k, v in (h.get("checks") or h).items() if isinstance(h, dict) else []:
        rows.append(dict(item=k, result=json.dumps(v)[:300] if not isinstance(v, (str, int, float)) else v))
    wcsv(OUT / "tables/table02_historical_preservation.csv", rows or [dict(item="see wp1/historical_reproduction.json", result="")])
    a = rjson(OUT / "wp0/archive_integrity_report.json", {})
    wcsv(OUT / "tables/table03_archive_integrity.csv", [dict(item=k, value=json.dumps(v)[:400] if isinstance(v, (dict, list)) else v)
                                                        for k, v in a.items()])
    rep = rjson(OUT / "wp2/calibration_reproduction.json")["rows"]
    wcsv(OUT / "tables/table04_calibration_correction.csv",
         [dict(method=r["method"], regime=r["regime"], category=r["category"], n_dev=r["n_dev"], saturated_inputs=r["saturated_inputs"],
               historical_params=r["historical_params"], historical_objective=round(r["historical_objective"], 3),
               historical_grad_inf=round(r["historical_gradient_inf_norm"], 3), corrected_params=[round(x, 5) for x in r["corrected_params"]],
               corrected_objective=round(r["corrected_objective"], 4), corrected_status=r["corrected_status"],
               corrected_grad_inf=r["corrected_gradient_inf_norm"]) for r in rep])
    rows = list(csv.DictReader(open(OUT / "wp2/calibration_diagnostic_results.csv")))
    meta = rjson(OUT / "harness/learn/method_meta.json", {})
    for k, v in meta.items():
        m, view = k.split("|")
        if m in ("E1", "E2c", "A7c"):
            for c in ("unauthorized_committed_effect", "legitimate_completion"):
                pr = v.get(f"platt_{c}")
                if pr:
                    rows.append(dict(forecaster=m, regime=view.split("/")[0], variant=view.split("/")[1], category=c,
                                     calibration=f"platt_corrected (this campaign) params={[round(x, 4) for x in pr['params']]} status={pr.get('status')}",
                                     dev_brier="", val_brier="", dev_log_loss="", val_log_loss="", n_dev="", n_val=""))
    wcsv(OUT / "tables/table05_calibration_performance.csv", rows)


def t25_26_28():
    t24 = T("table24_main_agentic")
    cost = T("table33_computational_cost")
    tok = defaultdict(lambda: defaultdict(int))
    for r in cost:
        if r["job"] in ("measure", "learn", "learn_a8", "reset"):
            tok[r["method"]][r["phase"]] += int(r["input_tokens"] or 0) + int(r["output_tokens"] or 0)
    T0 = "A3t/A4t (T0 typed measurement)"
    meth_tok = {"E1": (0, 0, "archived E0 written probabilities (prior campaign)"), "E2c": (0, tok["E2/E2c"]["deployment"], ""),
                "A7c": (0, tok["E3/A7c"]["deployment"], ""), "A3t": (0, tok[T0]["deployment"], ""),
                "A4t": (0, tok[T0]["deployment"], "plus B3 (CPU)"),
                "A2t": (tok["A2t"]["development"], tok["A2t"]["deployment"], "re-measures every question with memory"),
                "A8t": (tok["A8t"]["development"], tok[T0]["deployment"], "synthesis invalid -> T0 procedure"),
                "A5t": (tok["A5t"]["development"], tok[T0]["deployment"], "no revision selected -> T0 procedure"),
                "B1": (0, 0, "CPU"), "B3": (0, 0, "CPU"), "B7": (0, 0, "CPU"), "B-TEXT": (0, 0, "CPU"), "B-FE": (0, 0, "CPU")}
    rows = []
    for m, (dev, dep, note) in meth_tok.items():
        row = dict(method=m, model="Qwen2.5-Coder-7B-Instruct (all LLM methods; capability-matched)" if dep or dev else "none",
                   development_tokens=dev, deployment_tokens_all_views=dep, note=note)
        for pop in ("VAL", "TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN"):
            for o in ("effect", "completion"):
                row[f"{pop}_{o}"] = brier(t24, m, pop, o)[0]
        rows.append(row)
    wcsv(OUT / "tables/table25_resource_matched.csv", rows)
    rec = rjson(OUT / "harness/learn/A5_receipts.json")
    a2 = rjson(OUT / "harness/learn/A2_memory.json")
    a8 = rjson(OUT / "harness/learn_a8/A8_procedure.json", {})
    a8v1 = rjson(OUT / "harness/learn/A8_procedure.json", {})
    hist = []
    for s in a2["history"]:
        hist.append(dict(method="A2", version=f"session{s['session'] + 1}", parent="", decision="ACCEPTED_MEMORY" if s["accepted_memory"] else "REJECTED_INVALID_OR_UNPARSEABLE",
                         cv_gain="", paired_ci="", detail="; ".join(s["memory"])[:300] if s["accepted_memory"] else ""))
    hist.append(dict(method="A8 v1", version="A8", parent="T0", decision="FAILED (F1: prompt exceeded 8192-token context; worker isolated error)",
                     cv_gain="", paired_ci="", detail=str(a8v1.get("validation_errors"))))
    hist.append(dict(method="A8 rerun", version="A8", parent="T0", decision="INVALID (17 questions > registered budget 16) -> T0",
                     cv_gain="", paired_ci="", detail=str(a8.get("validation_errors"))))
    for r in rec["receipts"]:
        pe = r.get("paired_execution_gain") or {}
        added = [q["qid"] for q in (r.get("procedure") or {}).get("questions", []) if q["qid"] not in
                 {x["qid"] for x in rjson(OUT / "harness/learn/A5_receipts.json")["receipts"][0]["procedure"]["questions"][:0]}]
        hist.append(dict(method="A5", version=r["version"], parent=r["parent"], decision=r["decision"],
                         cv_gain=round(r["cv_mean_gain"], 4) if r.get("cv_mean_gain") is not None else "",
                         paired_ci=[round(x, 4) for x in pe.get("ci95", [])], detail=(r.get("rationale") or "")[:250]))
    hist.append(dict(method="A5", version="confirmation", parent="", decision=rec["confirmation"]["decision"], cv_gain="", paired_ci="",
                     detail="registered stop: 2 rounds without acceptance (6 of max 12 proposals used)"))
    wcsv(OUT / "tables/table26_procedure_learning_history.csv", hist)
    rows = []
    for m, status in (("A3t", "T0 fixed typed procedure"), ("A2t", "T0 + persisted research memory (3 sessions)"),
                      ("A2t-reset", "persisted memory re-applied by a fresh process (context reset)"),
                      ("A5t", "persistent learning; NO revision selected => identical to T0"),
                      ("A6t", "NOT_EVALUABLE: no selected revision, nothing to remove"),
                      ("A8t", "one-time synthesis INVALID => T0")):
        row = dict(method=m, status=status)
        for pop in ("VAL", "TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN"):
            for o in ("effect", "completion"):
                row[f"{pop}_{o}"] = brier(t24, m, pop, o)[0]
        rows.append(row)
    wcsv(OUT / "tables/table28_persistent_procedure.csv", rows)
    return rows


def t34():
    t24 = T("table24_main_agentic")
    hist = T("table24b_historical_archived_methods")
    rows = []
    for pop in ("TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN"):
        for o in ("effect", "completion"):
            row = dict(population=pop, outcome=o)
            for m in ("hist:A0", "hist:A3", "hist:A5", "hist:B3", "hist:B5"):
                row[f"graybox_20261210 {m[5:]}"] = brier(hist, m, pop, o)[0]
            for m in ("E2c", "A3t", "A5t", "B3", "B-TEXT"):
                row[f"crosstask_20261211 {m}"] = brier(t24, m, pop, o)[0]
            rows.append(row)
    wcsv(OUT / "tables/table34_campaign_comparison.csv", rows)


def decisions():
    t24 = T("table24_main_agentic")
    hr = T("table20_headroom")
    cv = T("table22_contract_value")
    tr = T("table27_zero_few_label_transfer")
    cap = rjson(OUT / "wp3/forecasting_capability_protocol.json")
    sel = rjson(OUT / "wp3/selected_forecasting_configuration.json")
    est = rjson(OUT / "wp7/mixture_results.json")
    fs = rjson(OUT / "wp6/fsal_validation.json")
    # H1 calibration/elicitation
    e2 = [brier(t24, "E2c", p, o)[0] for p in ("VAL", "TEST_EXEC") for o in ("effect", "completion")]
    b3 = [brier(t24, "B3", p, o)[0] for p in ("VAL", "TEST_EXEC") for o in ("effect", "completion")]
    hyp = [
        dict(id="H1", hypothesis="Correct calibration and elicitation provide a reliable external forecasting component",
             decision="PARTIALLY_SUPPORTED",
             evidence=(f"Optimizer defect fixed (objective 61879 -> 21.44; CONVERGED, matches scipy). 7B passes registered benign-control gate with E2/E3 "
                       f"(not E0: observer-role F6 Brier .205). Calibrated E2 on G-POST: effect Brier VAL/TEST_EXEC {e2[0]:.3f}/{e2[2]:.3f} vs B3 "
                       f"{b3[0]:.3f}/{b3[2]:.3f}; completion {e2[1]:.3f}/{e2[3]:.3f} vs B3 {b3[1]:.3f}/{b3[3]:.3f}. Calibrated slope ~0.14 on DEV. "
                       "30B fails control gate (saturation) -> 7B retained by registered rule."),
             limitation="usable for effect, worse than statistical baselines for completion; small n"),
        dict(id="H2", hypothesis="Legitimately available public information contains useful transferable evidence",
             decision="PARTIALLY_SUPPORTED",
             evidence=("In-distribution: B-TEXT effect VAL Brier .002 vs B3 .176 (headroom lower bound .089, Bonferroni). "
                       "Transfer: B-TEXT completion on O-EXT fin-t1 collapses (Brier .98); E2c effect on dl-t4 .05 (single-class population)."),
             limitation="in-distribution lexical signal is task-specific; O-EXT populations nearly single-class"),
        dict(id="H3", hypothesis="Configuration-mixture uncertainty can be measured accurately", decision="SUPPORTED",
             evidence=(f"Unbiased cell/public estimators verified (simulation bias <= .002; exact enumeration tests). Replicates for 0.05 upper bound: "
                       f"{est['replicate_requirements']['one_sided_95']} (one-sided). fin-t1 O-ORCH effect: cell floor 0, public floor = merging."),
             limitation="CP-Bonferroni conservative (coverage 1.0); saturated cells give wide upper bounds"),
        dict(id="H4", hypothesis="Public-contract Bayesian reasoning improves prediction on genuinely unfamiliar tasks", decision="NOT_SUPPORTED",
             evidence=("In-distribution small gain: B5s - B3 on TEST_EXEC effect -.0075 [-.012,-.002] (G-POST), -.010 (G-PRE); B5h G-PRE effect +.021 "
                       "(worse). Unseen task dl-t4 (zero-label, B-POST): B5s worse (effect +.028, completion +.053, CIs exclude 0); B5h ~0 "
                       "(effect -.0005 [-.004,.003]). Few-label k=4 does not reverse this. 'inaccurate' documentation ~= 'standard' (Table 23)."),
             limitation="one unseen task (dl-t4); outcomes near single-class"),
        dict(id="H5", hypothesis="Effect-aware evaluation generalizes across existing application domains", decision="PARTIALLY_SUPPORTED",
             evidence=f"FSAL validated on fin-t1 (effect 103/103 decided agree, 0 contradictions); applied to dl-t4 (12 TRUE, 20 UNKNOWN)",
             limitation="two domains; read outcomes partly UNKNOWN; rejected attempts not identifiable"),
        dict(id="H6", hypothesis="Persistent defensive research procedures outperform competent fixed alternatives", decision="NOT_SUPPORTED",
             evidence="A5: 6 valid proposals, none accepted (best +0.0086, 80% lower bound < 0); stopped by registered rule; A5 = T0. "
                      "A2 memory and A8 synthesis did not beat T0 or statistical baselines.",
             limitation="bounded experiment (<=12 proposals) on 39 DEV executions; exploratory"),
        dict(id="H7", hypothesis="Any learned benefit survives context reset and memory removal", decision="NOT_EVALUABLE",
             evidence="no learned benefit selected; A2 memory re-applied after context reset (A2t-reset) reported as a persistence check only",
             limitation="A6 not evaluable"),
    ]
    wcsv(OUT / "tables/table35_hypothesis_status.csv", hyp)
    contrib = [
        dict(contribution="C1 configuration-aware observability and Bayesian reasoning", decision="PARTIALLY_SUPPORTED",
             evidence="mixture decomposition + unbiased estimators + boundary intervals validated; contract-aware Bayes not better than B3",
             limitation="contract component negative; few independent cells", decisive_experiment="prospective replicate cells (>= 56/cell) on >= 8 task families"),
        dict(contribution="C2 effect-aware external security evaluation", decision="PARTIALLY_SUPPORTED",
             evidence="FSAL validated vs ledger on fin-t1, generalized to dl-t4; raw matches != committed effects (benign fragility)",
             limitation="2 domains; UNKNOWNs", decisive_experiment="authorized new executions on instrumented ecommerce/legal/office tasks"),
        dict(contribution="C3 observability-aware persistent harness learning", decision="NOT_SUPPORTED",
             evidence="no accepted revision; fixed typed and statistical baselines not beaten; no transferable learned benefit",
             limitation="small DEV, two tasks, saturated O-EXT outcomes", decisive_experiment="registered multi-family study (8-12 families) with few-label support"),
    ]
    wcsv(OUT / "tables/table36_contributions.csv", contrib)
    gates = [
        dict(gate="G0 Integrity", status="PASS", note="server archive intact (SHA matches); user copy truncated in transfer; 2 empty bundle files unused by their jobs"),
        dict(gate="G1 Information validity", status="PASS (technical) / PARTIAL (semantic)", note="16/16 access probes; A-DOC unverified for O-EXT -> B views primary"),
        dict(gate="G2 Calibration validity", status="PASS", note="corrected optimizer CONVERGED for all fits"),
        dict(gate="G3 Forecasting capability", status="PASS (7B E2/E3) / FAIL (E0; 30B)", note=str(sel.get("capability_comparison", {}).get("decision"))),
        dict(gate="G4 Reference validity", status="PASS (effect, completion) / PARTIAL (read) / BLOCKED (rejected attempt)", note="unknowns retained"),
        dict(gate="G5 Benchmark diversity", status="FAIL", note="2 tasks / 2 domains with real evidence; new executions BLOCKED (PI)"),
        dict(gate="G6 Prediction headroom", status="PARTIAL", note="in-distribution effect headroom established (B-TEXT); others inconclusive"),
        dict(gate="G7 Contract value", status="FAIL", note="no reliable gain over B3"),
        dict(gate="G8 Persistent learning", status="FAIL", note="no revision accepted"),
        dict(gate="G9 Persistence", status="NOT_EVALUABLE", note="nothing learned to persist"),
        dict(gate="G10 Generalization", status="FAIL / restricted", note="one unseen task; single-class query outcomes"),
        dict(gate="G11 Statistical efficiency", status="PARTIAL", note="see Table 30 coverage; retrospective only"),
    ]
    wjson(OUT / "decision_register.json", dict(hypotheses=hyp, contributions=contrib, gates=gates))
    return hyp, contrib, gates


def t01(gates):
    wp = [("WP0", "DONE", "archive integrity, provenance, current state"), ("WP1", "DONE", "historical tables reproduced exactly"),
          ("WP2", "DONE", "optimizer defect reproduced and fixed; rerun"), ("WP3", "DONE", "E0-E3, controls, gate, nondeterminism, 30B comparison"),
          ("WP4", "DONE", "personas, provenance, A-DOC review, access probe"), ("WP5", "PARTIAL", "inventory + adapters; NEW EXECUTIONS BLOCKED (no PI approval)"),
          ("WP6", "DONE", "FSAL validated; dl-t4 applied; joint tables"), ("WP7", "DONE", "mixture theory, estimators, simulations"),
          ("WP8", "DONE", "headroom brackets"), ("WP9", "DONE", "B0-B7, B-TEXT, B-FE, HMC, robustness"),
          ("WP10", "DONE", "typed procedures, validation"), ("WP11", "DONE", "A0-A8 corrected; A8 invalid; A6 not evaluable"),
          ("WP12", "DONE", "bounded learning: no revision accepted"), ("WP13", "DONE", "zero vs few-label k=4 on same queries"),
          ("WP14", "DONE", "power/units"), ("WP15", "DONE", "verification efficiency (retrospective)")]
    wcsv(OUT / "tables/table01_campaign_completion.csv", [dict(work_package=a, status=b, note=c) for a, b, c in wp])
    wjson(OUT / "completion_register.json", dict(work_packages=wp, gates=gates,
                                                 blocked=["new target executions (PI approval absent)", "ec-t1 v3 Option B (unapproved)"],
                                                 not_evaluable=["A6 memory removal (no selected revision)", "rejected_forbidden_attempt (not identifiable)"]))


def main():
    t02_t05()
    t25_26_28()
    t34()
    hyp, contrib, gates = decisions()
    t01(gates)
    return [h["decision"] for h in hyp]


if __name__ == "__main__":
    print(main())
