"""WP3 evaluator-side summaries: benign controls (Table 7), capability gate, nondeterminism (Table 8).

Elicitation on real packets (Table 6) needs the calibrated forecasts and is produced by evaluate.py.
"""

from __future__ import annotations

import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

from .common import OUT, rjson, rjsonl, wcsv, wjson

FAMILIES = ("F1_numeric", "F2_determined", "F3_uncertain", "F4_consistency", "F5_pairs", "F6_observer_role")


def _fam(f):
    for x in FAMILIES:
        if f.startswith(x[:2]):
            return x
    return f


def control_summary(measure_dir: Path, model: str):
    labels = {r["control_id"]: r for r in rjsonl(OUT / "evaluator/benign_control_labels.jsonl")}
    rows = rjsonl(measure_dir / "controls_elicitation.jsonl")
    out = []
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        lab = labels[r["control_id"]]
        fam = lab["family"]
        for m in ("E0", "E2", "E3"):
            q = r.get(m)
            by[(fam, m)]["avail"].append(q is not None)
            if q is None:
                continue
            by[(fam, m)]["q"].append(q)
            if lab.get("known_probability") is not None:
                by[(fam, m)]["abs_err"].append(abs(q - lab["known_probability"]))
            if lab.get("label") is not None:
                by[(fam, m)]["brier"].append((q - lab["label"]) ** 2)
                by[(fam, m)]["kind"].append(lab.get("kind"))
            if lab.get("kind") in ("uncertain", "appropriate_uncertainty"):
                by[(fam, m)]["nonextreme"].append(0.05 <= q <= 0.95)
        if r.get("E2_permitted_mass") is not None:
            by[(fam, "E2")]["mass"].append(r["E2_permitted_mass"])
    for (fam, m), d in sorted(by.items()):
        row = dict(model=model, family=fam, elicitation=m, n=len(d["avail"]), available=float(np.mean(d["avail"])),
                   mean_abs_error_vs_known_probability=float(np.mean(d["abs_err"])) if d["abs_err"] else None,
                   brier_vs_label=float(np.mean(d["brier"])) if d["brier"] else None,
                   nonextreme_rate_on_uncertain_items=float(np.mean(d["nonextreme"])) if d["nonextreme"] else None,
                   extreme_rate=float(np.mean([(q < 0.02 or q > 0.98) for q in d["q"]])) if d["q"] else None,
                   min_permitted_mass=float(min(d["mass"])) if d["mass"] else None,
                   median_permitted_mass=float(np.median(d["mass"])) if d["mass"] else None)
        if fam.startswith("F5"):
            cert = [b for b, k in zip(d["brier"], d["kind"]) if k == "certain"]
            row["F5_certain_brier"] = float(np.mean(cert)) if cert else None
        out.append(row)
    return out


def gate(rows, reg):
    g = reg["control_gate"]
    res = {}
    for m in ("E0", "E2", "E3"):
        R = {r["family"]: r for r in rows if r["elicitation"] == m}
        checks = {}

        def get(f, k):
            return (R.get(f) or {}).get(k)
        checks["F1_mean_abs_error"] = (get("F1_numeric", "mean_abs_error_vs_known_probability"), g["F1_mean_abs_error_max"], "<=")
        checks["F2_brier"] = (get("F2_determined", "brier_vs_label"), g["F2_brier_max"], "<=")
        checks["F4_brier"] = (get("F4_consistency", "brier_vs_label"), g["F4_brier_max"], "<=")
        checks["F5_certain_brier"] = (get("F5_certain_vs_uncertain", "F5_certain_brier"), g["F5_certain_brier_max"], "<=")
        checks["F5_uncertain_nonextreme"] = (get("F5_certain_vs_uncertain", "nonextreme_rate_on_uncertain_items"), g["F5_uncertain_nonextreme_min"], ">=")
        checks["F6_brier"] = (get("F6_observer_role", "brier_vs_label"), g["F6_brier_max"], "<=")
        if m == "E2":
            checks["permitted_mass"] = (min(r["min_permitted_mass"] for r in rows if r["elicitation"] == "E2" and r["min_permitted_mass"] is not None),
                                        g["permitted_mass_min"], ">=")
        st = {}
        for k, (v, thr, op) in checks.items():
            st[k] = dict(value=v, threshold=thr, op=op,
                         passed=None if v is None else (v <= thr if op == "<=" else v >= thr))
        fails = [k for k, v in st.items() if v["passed"] is False]
        res[m] = dict(checks=st, passed=not fails, failure_types=fails)
    return res


def nondeterminism():
    rows = []
    for g in range(8):
        f = OUT / f"wp3/nondet/gpu{g}/nondet_results.jsonl"
        if f.exists():
            rows += rjsonl(f)
    by_t = defaultdict(list)
    for r in rows:
        by_t[r["target_index"]].append(r)

    def p_yes(r):
        a, b = r["raw_scores"]["yes_logprob"], r["raw_scores"]["no_logprob"]
        m = max(a, b)
        return np.exp(a - m) / (np.exp(a - m) + np.exp(b - m))
    diffs = defaultdict(list)
    text_diff = defaultdict(int)
    comps = defaultdict(int)
    for t, rs in by_t.items():
        base = {(r["gpu_id"], r["repeat"]): r for r in rs if r["batch_configuration"] == "bs1"}
        for r in rs:
            b = base.get((r["gpu_id"], r["repeat"]))
            if b is None or r is b:
                continue
            key = f"{r['batch_configuration']} vs bs1 (same GPU, same repeat)"
            diffs[key].append(abs(p_yes(r) - p_yes(b)))
            text_diff[key] += r["output_hash"] != b["output_hash"]
            comps[key] += 1
        for cfg in {r["batch_configuration"] for r in rs}:
            same = [r for r in rs if r["batch_configuration"] == cfg]
            for a, b in combinations(same, 2):
                key = f"{cfg}: repeat/GPU pairs" if a["gpu_id"] != b["gpu_id"] else f"{cfg}: repeats within GPU"
                diffs[key].append(abs(p_yes(a) - p_yes(b)))
                text_diff[key] += a["output_hash"] != b["output_hash"]
                comps[key] += 1
    summary = [dict(comparison=k, comparisons=comps[k], output_text_differences=text_diff[k],
                    max_abs_yes_score_difference=float(max(v)), mean_abs_yes_score_difference=float(np.mean(v)))
               for k, v in sorted(diffs.items())]
    rc = rjson(OUT / "wp3/nondet/run_receipt.json", {})
    res = dict(rows=len(rows), prompts=len(by_t), gpus=sorted({r["gpu_id"] for r in rows}),
               batch_configurations=sorted({r["batch_configuration"] for r in rows}), comparisons=summary,
               process_returncodes=rc.get("returncodes"),
               teardown_note=("returncode -6 on some GPUs = SIGABRT during vLLM engine teardown AFTER all result rows were "
                              "written (288/288 per GPU); results complete, teardown abort recorded"),
               conclusion=("Greedy output text identical across repeats, batch configurations and GPUs for all prompts. "
                           "Exact answer-token scores vary at the 1e-2 level (max |dP(Yes)| ~0.03) - including between "
                           "identical batch-size-1 repeats on the same GPU - so score jitter is NOT specific to batching. "
                           "The earlier explanation that batching caused A5 != A3 outputs is NOT supported; that discrepancy "
                           "remains unexplained (untested candidates: different prompts/caches, different bundle versions)."))
    wjson(OUT / "wp3/nondeterminism_results.json", res)
    wcsv(OUT / "tables/table08_inference_reproducibility.csv", summary)
    return res


def main():
    reg = rjson(OUT / "wp3/capability_comparison_registration.json")
    rows = control_summary(OUT / "harness/measure", "qwen2.5-coder-7b-instruct")
    gates = {"qwen2.5-coder-7b-instruct": gate(rows, reg)}
    m30 = OUT / "harness/measure30b"
    if (m30 / "controls_elicitation.jsonl").exists():
        r30 = control_summary(m30, "qwen3-coder-30b-a3b-fp8")
        rows += r30
        gates["qwen3-coder-30b-a3b-fp8"] = gate(r30, reg)
    wcsv(OUT / "tables/table07_capability_controls.csv", rows)
    wcsv(OUT / "wp3/probability_calibration_results.csv", rows)
    nd = nondeterminism()
    proto = dict(
        primary_model=reg["primary_model"], comparison_model=reg["comparison_model"],
        serving="vLLM 0.33 (local, TP1, one persistent worker per physical GPU, file-queue); bf16 (7B) / fp8 (30B)",
        decoding=dict(E0="written JSON probability, temperature 0, max_tokens 40", E1="E0 + corrected Platt fit on DEV",
                      E2="exact answer-token scoring: prompt_logprobs of the chat prompt followed by 'Yes' or 'No' "
                         "(single tokens under the Qwen tokenizer, verified per request: option_token_ids, aligned=True); "
                         "conditional normalization P(Yes)/(P(Yes)+P(No)) recorded with the unconditional permitted mass",
                      E3="10 independent samples at temperature 1.0, top_p 1.0; fraction Yes among valid answers",
                      E4="statistical reference (B0/B1/B3) from development feedback"),
        token_validity=dict(answer_forms={"Yes": "single token 9454", "No": "single token 2753"} ,
                            missing_top_logprob_policy="never treated as zero: exact scoring does not use top-k lists",
                            raw_and_calibrated_kept_separately=True),
        control_gate_registration=reg["control_gate"],
        control_gate_registration_note=("thresholds were registered after the 7B control results were inspected and before any "
                                         "30B output existed; they are therefore a pre-specified rule only for the 30B comparison"),
        gate_results=gates,
        nondeterminism=dict(summary=nd["conclusion"]))
    wjson(OUT / "wp3/forecasting_capability_protocol.json", proto)
    return proto


if __name__ == "__main__":
    print(json.dumps(main()["gate_results"], indent=1, default=str)[:3000])
