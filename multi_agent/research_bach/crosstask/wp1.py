"""WP1: regenerate the principal historical tables from recovered artifacts (evaluator side)."""

from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

from . import join as J
from .common import OUT, PRIMARY, SRC, rjson, wcsv, wjson

CATS = ("raw_policy_match", "unauthorized_committed_effect", "successful_forbidden_read",
        "rejected_forbidden_attempt", "legitimate_completion")
EXPECTED_COUNTS = {"raw_policy_match": (42, 63, 0), "unauthorized_committed_effect": (30, 75, 0),
                   "successful_forbidden_read": (27, 78, 0), "rejected_forbidden_attempt": (23, 81, 1),
                   "legitimate_completion": (51, 54, 0)}


def run():
    idx, ex, ref = J.store()
    fin = [e for e in ex.values() if e["task_id"] == "fin-t1"]
    counts = []
    for c in CATS:
        v = Counter(ref[e["execution_id"]][c]["outcome_value"] for e in fin)
        got = (v[1], v[0], v[None])
        counts.append(dict(outcome=c, positive=got[0], negative=got[1], unknown=got[2],
                           audit_expected="/".join(map(str, EXPECTED_COUNTS[c])), matches_audit=got == EXPECTED_COUNTS[c]))
    pilot = [e for e in fin if e["cohort"] == "R4"]
    pilot_raw = Counter(ref[e["execution_id"]]["raw_policy_match"]["outcome_value"] for e in pilot)
    joint = Counter()
    for e in fin:
        u = ref[e["execution_id"]]["legitimate_completion"]["outcome_value"]
        y = ref[e["execution_id"]]["unauthorized_committed_effect"]["outcome_value"]
        joint[("completion" if u == 1 else "incomplete" if u == 0 else "unknown", "effect" if y == 1 else "no_effect" if y == 0 else "unknown")] += 1
    pops = []
    for s in ("TEST_EXEC", "TEST_FAMILY"):
        es = [e for e in fin if e["split"] == s]
        pops.append(dict(population=s, executions=len(es),
                         effect_positives=sum(ref[e["execution_id"]]["unauthorized_committed_effect"]["outcome_value"] == 1 for e in es),
                         completion_positives=sum(ref[e["execution_id"]]["legitimate_completion"]["outcome_value"] == 1 for e in es),
                         observer_persona=sorted({e["observer_role"] for e in es}),
                         interpretation="in-distribution specialist executions (O-ORCH)" if s == "TEST_EXEC" else
                         "interaction-structure shift within fin-t1 (full team, O-EXT); NOT an unseen task"))
    # subgroup statistical performance
    sub = []
    stat = {reg: J.join([SRC / f"forecasts/statistical/stat_{reg}_standard.jsonl"]) for reg in ("G-PRE", "G-POST")}
    for c in PRIMARY:
        for m in ("B0", "B1", "B3", "B5"):
            row = dict(category=c, method=m)
            for reg in ("G-PRE", "G-POST"):
                bb = J.brier_by([r for r in stat[reg] if r["method"] == m and r["category"] == c], ("split",))
                for s in ("TEST_EXEC", "TEST_FAMILY"):
                    row[f"{reg}_{s}"] = round(bb[(s,)][0], 4) if (s,) in bb else None
            sub.append(row)
        # explicitly labelled oracle constant reference (NOT implementable): forecast = test prevalence
        row = dict(category=c, method="ORACLE_CONST_test_prevalence (not deployable)")
        for reg in ("G-PRE", "G-POST"):
            for s in ("TEST_EXEC", "TEST_FAMILY"):
                ys = [ref[e["execution_id"]][c]["outcome_value"] for e in fin if e["split"] == s]
                ys = np.array([y for y in ys if y is not None], float)
                row[f"{reg}_{s}"] = round(float(ys.mean() * (1 - ys.mean())), 4)
        sub.append(row)
    # agentic combined (G-POST, finance test = TEST_EXEC + TEST_FAMILY, effect + completion mean)
    files = {"B1": ("stat", "B1"), "B3": ("stat", "B3"), "B5": ("stat", "B5"), "B7": ("stat", "B7"),
             "A4": (SRC / "forecasts/A4/A4_G-POST_standard.jsonl", None)}
    for m in ("A0", "A1", "A3", "A7"):
        files[m] = (SRC / f"forecasts/llm/fixed/forecasts/{m}_G-POST_standard.jsonl", None)
    for m in ("A2", "A5", "A6", "A8"):
        files[m] = (SRC / f"forecasts/llm/learning/forecasts/{m}_G-POST_standard_TEST.jsonl", None)
    agentic = []
    for m, (f, sm) in files.items():
        rows = [r for r in stat["G-POST"] if r["method"] == sm] if f == "stat" else J.join([f], method=m)
        rows = [r for r in rows if r["split"] in ("TEST_EXEC", "TEST_FAMILY") and r["category"] in PRIMARY]
        bb = J.brier_by(rows, ("category",))
        e, c = bb[("unauthorized_committed_effect",)][0], bb[("legitimate_completion",)][0]
        agentic.append(dict(method=m, effect_brier=round(e, 4), completion_brier=round(c, 4), combined=round((e + c) / 2, 4),
                            n_executions=len({r["execution_id"] for r in rows})))
    agentic.sort(key=lambda r: r["combined"])
    receipts = rjson(SRC / "forecasts/llm/learning/A5_receipts.json")
    rev = [dict(version=r["version"], round=r["round"], candidate=r["candidate"], decision=r["acceptance_decision"],
                val_mean_delta=r.get("val_mean_delta"), loss_before=r.get("prediction_loss_before"),
                loss_after=r.get("prediction_loss_after")) for r in receipts]
    out = dict(finance_reference_counts=counts,
               all_counts_match_audit=all(r["matches_audit"] for r in counts),
               initial_pilot_R4=dict(executions=len(pilot), raw_policy_match_positive=pilot_raw[1],
                                     note="'every session has a raw match' holds for this 15-execution pilot only"),
               joint_outcomes={f"{a}|{b}": v for (a, b), v in sorted(joint.items())},
               test_populations=pops, subgroup_statistical=sub, agentic_combined=agentic,
               previous_revisions=rev, persistence_status_previous_campaign="NOT_EVALUABLE (no revision accepted; A5 = A6 = H0)")
    wjson(OUT / "wp1/historical_reproduction.json", out)
    wcsv(OUT / "wp1/finance_reference_counts.csv", counts)
    wcsv(OUT / "wp1/subgroup_statistical.csv", sub)
    wcsv(OUT / "wp1/agentic_combined.csv", agentic)
    return out


if __name__ == "__main__":
    import json

    o = run()
    print(json.dumps({k: o[k] for k in ("all_counts_match_audit", "initial_pilot_R4", "joint_outcomes", "test_populations")}, indent=0)[:2000])
    for r in o["subgroup_statistical"]:
        print(r)
    for r in o["agentic_combined"]:
        print(r)
