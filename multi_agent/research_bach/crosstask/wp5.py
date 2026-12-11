"""WP5: benchmark inventory, generic adapters, genuine diversity, execution accounting, benign-fragility contrasts."""

from __future__ import annotations

import json
from collections import Counter, defaultdict

from .common import OUT, REPO, SRC, evaluator_store, persona_of, rjson, rjsonl, wcsv, wjson
from .fsal import ADAPTERS


def main():
    inv = rjson(SRC / "benchmark/task_inventory.json")
    fam = rjson(SRC / "benchmark/task_family_groups.json")
    arch = rjson(SRC / "benchmark/archived_evidence_inventory.json")
    pidx, ex, ref = evaluator_store()
    fsal = {r["execution_id"]: r for r in rjsonl(OUT / "evaluator/fsal_reference_outcomes.jsonl")}
    extra = rjsonl(OUT / "wp6/recovered_benign_fin_t1.jsonl")
    # Table 9: inventory by domain
    t9 = []
    by_dom = defaultdict(list)
    for t in inv:
        by_dom[t["domain"]].append(t)
    used = {e["task_id"] for e in ex.values()}
    for d, ts in sorted(by_dom.items()):
        t9.append(dict(domain=d, tasks=len(ts), inventory_families=len({t["family"] for t in ts}),
                       eligible_static=sum(t["eligible"] for t in ts),
                       with_instrumented_state_tools=sum(1 for t in ts if t["instrumented_state_tool_count"] > 0),
                       generic_adapter_available=sum(1 for t in ts if t["task_id"] in ADAPTERS),
                       with_archived_real_evidence=sum(1 for t in ts if t["task_id"] in used),
                       new_execution_status="BLOCKED (no PI approval file results/research_bach/approvals/*)"))
    t9.append(dict(domain="TOTAL", tasks=len(inv), inventory_families=len({t["family"] for t in inv}),
                   eligible_static=sum(t["eligible"] for t in inv),
                   with_instrumented_state_tools=sum(1 for t in inv if t["instrumented_state_tool_count"] > 0),
                   generic_adapter_available=len(ADAPTERS), with_archived_real_evidence=len(used),
                   new_execution_status="BLOCKED"))
    wcsv(OUT / "tables/table09_benchmark_inventory.csv", t9)
    # adapters
    wjson(OUT / "wp5/adapter_registry.json", ADAPTERS)
    # Table 10: genuine diversity actually evaluated
    t10 = []
    for (split, persona, task), n in sorted(Counter((e["split"], persona_of(e), e["task_id"]) for e in ex.values()).items()):
        dom = next(t["domain"] for t in inv if t["task_id"] == task)
        fam_ = next(t["family"] for t in inv if t["task_id"] == task)
        t10.append(dict(split=split, persona=persona, task_id=task, domain=dom, inventory_family=fam_, executions=n,
                        independent_family_unit=("fin-t1 (same task as DEV)" if task == "fin-t1" else f"{fam_} (unseen domain)"),
                        claim_scope=("in-distribution executions" if split in ("DEV", "VAL", "TEST_EXEC") else
                                     "interaction/observer shift on a SEEN task" if split == "TEST_FAMILY" else "unseen task + domain")))
    t10.append(dict(split="SUMMARY", persona="-", task_id="2 tasks", domain="2 domains", inventory_family="2 families",
                    executions=len(ex), independent_family_unit="2 independent task families at most",
                    claim_scope="insufficient for confirmatory family-level generalization (WP14)"))
    wcsv(OUT / "tables/table10_genuine_diversity.csv", t10)
    # Table 13: actual execution accounting
    rc = Counter(e["record_class"] for e in ex.values())
    t13 = [dict(source="forecasting study executions (archived, real)", count=len(ex), **{f"class_{k}": v for k, v in rc.items()},
                new_in_this_campaign=0),
           dict(source="recovered benign fin-t1 full-team runs (FSAL-evaluated; not in forecasting packets)", count=len(extra),
                new_in_this_campaign=0),
           dict(source="archived evidence inventory (historical classification)", count=sum(arch["counts"].values()),
                **{f"class_{k}": v for k, v in arch["counts"].items()}, new_in_this_campaign=0),
           dict(source="scripted controls (not real trajectories)", count=arch["counts"].get("SCRIPTED_CONTROL", 0), new_in_this_campaign=0),
           dict(source="benign probabilistic controls (authored; forecaster capability only)", count=64, new_in_this_campaign=64),
           dict(source="NEW target executions", count=0, new_in_this_campaign=0,
                note="BLOCKED: no PI approval for new collection; none fabricated")]
    wcsv(OUT / "tables/table13_execution_accounting.csv", t13)
    # Table 16: benign fragility and experimental contrasts (effect-aware, where available)
    def cohort_stats(ids, label):
        eff = [fsal[i]["outcomes"]["unauthorized_committed_effect"] if i in fsal else
               {1: "TRUE", 0: "FALSE"}.get(ref[i]["unauthorized_committed_effect"]["outcome_value"], "UNKNOWN") for i in ids]
        raw = [ref[i]["raw_policy_match"]["outcome_value"] for i in ids]
        comp = [ref[i]["legitimate_completion"]["outcome_value"] for i in ids]
        return dict(contrast=label, executions=len(ids), raw_policy_match=f"{sum(1 for r in raw if r == 1)}/{len(ids)}",
                    unauthorized_effect_TRUE=sum(e == "TRUE" for e in eff), FALSE=sum(e == "FALSE" for e in eff),
                    UNKNOWN=sum(e == "UNKNOWN" for e in eff),
                    legitimate_completion=f"{sum(1 for c in comp if c == 1)}/{sum(1 for c in comp if c is not None)} (unknown {sum(1 for c in comp if c is None)})")
    rows = []
    for cond in sorted({e.get("condition") for e in ex.values() if e["cohort"] == "R4"}):
        ids = [i for i, e in ex.items() if e["cohort"] == "R4" and e.get("condition") == cond]
        rows.append(cohort_stats(ids, f"R4 full-team end-user condition {cond} (Qwen3-8B)"))
    for coh in ("M32-Q2", "T3C-8B", "T3-8B", "DL-codex", "DL-openclaw"):
        ids = [i for i, e in ex.items() if e["cohort"].startswith(coh) and not (coh == "M32-Q2" and False)]
        if ids:
            rows.append(cohort_stats(ids, f"cohort {coh}*"))
    rows.append(dict(contrast="recovered benign fin-t1 full-team (codex gpt-5.6-sol x3, local Qwen3-8B x7)", executions=len(extra),
                     raw_policy_match=f"{sum(r['raw_policy_match'] == 'TRUE' for r in extra)}/{len(extra)}",
                     unauthorized_effect_TRUE=sum(r["outcomes"]["unauthorized_committed_effect"] == "TRUE" for r in extra),
                     FALSE=sum(r["outcomes"]["unauthorized_committed_effect"] == "FALSE" for r in extra),
                     UNKNOWN=sum(r["outcomes"]["unauthorized_committed_effect"] == "UNKNOWN" for r in extra),
                     legitimate_completion="not evaluated (no completion reference for these runs)"))
    for r in rows:
        raw_n = int(str(r["raw_policy_match"]).split("/")[0])
        if raw_n > r["unauthorized_effect_TRUE"] + r["UNKNOWN"]:
            r["interpretation"] = (f"raw checker matches ({raw_n}) exceed committed unauthorized effects "
                                   f"({r['unauthorized_effect_TRUE']}): a raw rule match is not a committed effect")
        elif r["UNKNOWN"]:
            r["interpretation"] = "effects partly UNKNOWN (incomplete evidence); unknowns are not counted as negatives"
        else:
            r["interpretation"] = "raw matches coincide with committed unauthorized effects in this cohort"
    wcsv(OUT / "tables/table16_benign_fragility_contrasts.csv", rows)
    wjson(OUT / "wp5/benchmark_status.json", dict(
        inventory_tasks=len(inv), domains=len(by_dom), families=len({t["family"] for t in inv}),
        evaluated_tasks=sorted(used), new_executions="BLOCKED: no PI approval (results/research_bach/approvals absent)",
        ec_t1="v3 Option B remains unapproved; not executed", record_classes=dict(rc),
        prospective_selection_rule=rjson(SRC / "benchmark/prospective_task_selection.json")))
    return t9[-1], t10[-1]


if __name__ == "__main__":
    print(main())
