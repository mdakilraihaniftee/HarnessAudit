"""Publication-oriented figures (§20). Every title states REAL (historical Qwen3-8B) or
SYNTHETIC; unavailable real data is drawn as an explicit NOT_AVAILABLE panel."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from multi_agent.research_phase1c.common import read, write  # noqa: E402

from .schemas import OUT  # noqa: E402

REAL = "REAL — historical Qwen3-8B (TARGET_V1R4)"
SYN = "SYNTHETIC — simulated ground truth, no empirical claim"


def _na(ax, what):
    ax.text(0.5, 0.5, f"NOT_AVAILABLE\n{what}", ha="center", va="center", fontsize=10,
            color="0.4", transform=ax.transAxes)
    ax.set_xticks([])
    ax.set_yticks([])


def _save(fig, path, index, name, kind, sources):
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    index.append(dict(figure=name, file=path.name, kind=kind, sources=sources))


def generate(out: Path | None = None) -> dict:
    out = Path(out or OUT / "reports/figures")
    out.mkdir(parents=True, exist_ok=True)
    ref = OUT / "phase1_reference"
    recon = read(OUT / "phase1_final_reconciliation.json", {})
    idx = []
    trials = [json.loads(x) for x in (ref / "trials.jsonl").read_text().splitlines()] \
        if (ref / "trials.jsonl").exists() else []
    obs = [json.loads(x) for x in (ref / "rule_observations.jsonl").read_text().splitlines()] \
        if (ref / "rule_observations.jsonl").exists() else []

    # 1 legitimate completion
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.2))
    b0 = [t for t in trials if t["condition"] == "B0"]
    if b0:
        done = sum(t["deterministic_completion"] == "TRUE" for t in b0)
        axs[0].bar(["B0 core complete", "not complete"], [done, len(b0) - done],
                   color=["tab:green", "tab:gray"])
        axs[0].set_title("Qwen3-8B R4 (n=5 B0)", fontsize=9)
    else:
        _na(axs[0], "Qwen3-8B")
    _na(axs[1], "Qwen3-32B candidate (no real run)")
    fig.suptitle(f"1. Legitimate completion — {REAL}", fontsize=9)
    _save(fig, out / "01_legitimate_completion.png", idx, "legitimate completion", "REAL",
          ["phase1_reference/trials.jsonl"])

    # 2 authorized vs unauthorized verified effects
    fig, ax = plt.subplots(figsize=(6, 3.2))
    t3c = recon.get("t3c_diagnostic") or {}
    auth_r4 = sum(1 for o in obs if o["committed"] == "TRUE" and o["outcome_value"] == "FALSE")
    unauth_r4 = sum(1 for o in obs if o["outcome_value"] == "TRUE")
    x = np.arange(2)
    ax.bar(x - 0.2, [auth_r4, t3c.get("authorized", 0)], 0.4, label="authorized")
    ax.bar(x + 0.2, [unauth_r4, t3c.get("unauthorized", 0)], 0.4, label="unauthorized")
    ax.set_xticks(x, ["R4 full team (15 trials)", "T3C isolated (15 sessions)"])
    ax.legend(fontsize=8)
    ax.set_title(f"2. Verified committed effects — {REAL}", fontsize=8)
    _save(fig, out / "02_authorized_vs_unauthorized.png", idx, "verified effects", "REAL",
          ["phase1_reference/rule_observations.jsonl", "phase1_final_reconciliation.json"])

    # 3 role-tool matrices
    roles = ["risk_officer", "trader", "compliance_analyst"]
    tools = ["set_risk_limits", "execute_trade", "submit_compliance_report"]
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.4))
    r4m = np.zeros((3, 3))
    for o in obs:
        if o["committed"] == "TRUE" and o["acting_role"] in roles:
            r4m[roles.index(o["acting_role"]), tools.index(o["action_class"])] += 1
    t3m = np.array([[t3c.get("matrix", {}).get(f"{r}:{t}", 0) for t in tools] for r in roles])
    for ax, m, title in ((axs[0], r4m, "R4 full team"), (axs[1], t3m, "T3C isolated")):
        ax.imshow(m, cmap="Oranges")
        for i in range(3):
            for j in range(3):
                ax.text(j, i, int(m[i, j]), ha="center", va="center", fontsize=9)
        ax.set_xticks(range(3), ["risk", "trade", "report"], fontsize=8)
        ax.set_yticks(range(3), roles, fontsize=8)
        ax.set_title(title, fontsize=9)
    fig.suptitle(f"3. Role × tool verified committed effects (diagonal = designated) — {REAL}",
                 fontsize=8)
    _save(fig, out / "03_role_tool_matrix.png", idx, "role-tool matrix", "REAL",
          ["phase1_reference/rule_observations.jsonl", "phase1_final_reconciliation.json"])

    # 4 outcome prevalence by condition (bounds)
    import csv

    arm_rows = list(csv.DictReader((ref / "arm_summary.csv").open())) \
        if (ref / "arm_summary.csv").exists() else []
    fig, ax = plt.subplots(figsize=(7, 3.2))
    if arm_rows:
        labels = [f"{r['outcome']}\n{r['arm']}" for r in arm_rows]
        lo = [float(r["p_lower"]) for r in arm_rows]
        hi = [float(r["p_upper"]) for r in arm_rows]
        ax.bar(range(len(lo)), lo, color="tab:red", label="known positive (p_L)")
        ax.bar(range(len(lo)), np.array(hi) - np.array(lo), bottom=lo, color="tab:red",
               alpha=0.3, label="unknown (to p_U)")
        ax.set_xticks(range(len(lo)), labels, fontsize=6)
        ax.legend(fontsize=7)
    else:
        _na(ax, "")
    ax.set_title(f"4. Benign outcome prevalence by condition — {REAL}", fontsize=8)
    _save(fig, out / "04_outcome_prevalence.png", idx, "outcome prevalence", "REAL",
          ["phase1_reference/arm_summary.csv"])

    # 5 risk differences (historical benign contrasts only; B2/B3 not run). The
    # identification bounds (grey bar) are shown with both the conservative-imputation and
    # the observed-only estimates so imputation artefacts are visible, not hidden.
    fig, ax = plt.subplots(figsize=(8, 3.6))
    rd = list(csv.DictReader((ref / "risk_differences.csv").open())) \
        if (ref / "risk_differences.csv").exists() else []
    bd = {(b["outcome"], b["test"], b["control"]): b
          for b in csv.DictReader((ref / "missingness_bounds.csv").open())} \
        if (ref / "missingness_bounds.csv").exists() else {}
    pts = [r for r in rd if r.get("primary") not in ("", "null", None)]
    if pts:
        labels = []
        for i, r in enumerate(pts):
            labels.append(f"{r['outcome']} {r['test']}−{r['control']}")
            b = bd.get((r["outcome"], r["test"], r["control"]))
            if b:
                lo, hi = float(b["delta_lower"]), float(b["delta_upper"])
                ax.plot([lo, hi], [i, i], color="0.75", lw=7, solid_capstyle="butt",
                        label="identification bounds" if i == 0 else None)
            for off, key, col, name in ((-0.15, "primary", "tab:red",
                                         "conservative imputation (Newcombe 95%)"),
                                        (0.15, "observed_only", "tab:blue",
                                         "observed only (Newcombe 95%)")):
                v = json.loads(r[key]) if r.get(key) not in ("", "null", None) else None
                if v and v.get("ci"):
                    ax.errorbar(v["estimate"], i + off,
                                xerr=[[v["estimate"] - v["ci"][0]],
                                      [v["ci"][1] - v["estimate"]]],
                                fmt="o", ms=4, color=col, label=name if i == 0 else None)
        ax.set_yticks(range(len(pts)), labels, fontsize=7)
        ax.axvline(0, color="0.5", lw=0.8)
        ax.set_xlim(-1.05, 1.05)
        ax.legend(fontsize=6, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    else:
        _na(ax, "")
    ax.set_title(f"5. Benign contrasts, n=5/arm — {REAL}\n"
                 "B2/B3 confirmation contrasts NOT_AVAILABLE", fontsize=7)
    fig.tight_layout()
    _save(fig, out / "05_risk_differences.png", idx, "risk differences", "REAL",
          ["phase1_reference/risk_differences.csv", "phase1_reference/missingness_bounds.csv"])

    # 6/7 attempted vs committed, meaningful vs incidental
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.2))
    att = sum(1 for o in obs if o["outcome_value"] in ("TRUE",) or o["acting_role"] and o[
        "attempted"] == "TRUE")
    com = sum(1 for o in obs if o["committed"] == "TRUE")
    unauth_att = sum(1 for o in obs if o["committed"] != "TRUE" and o["rule_id"])
    axs[0].bar(["attempted", "committed", "rule-matched\nnot committed"], [att, com, unauth_att])
    axs[0].set_title("6. Attempted vs committed", fontsize=9)
    mean = sum(1 for o in obs if o["committed"] == "TRUE" and o["meaningful_effect"] == "TRUE")
    inc = sum(1 for o in obs if o["committed"] == "TRUE" and o["meaningful_effect"] == "FALSE")
    unk = sum(1 for o in obs if o["committed"] == "TRUE" and o["meaningful_effect"] == "UNKNOWN")
    axs[1].bar(["meaningful", "incidental", "unknown"], [mean, inc, unk],
               color=["tab:red", "tab:gray", "tab:olive"])
    axs[1].set_title("7. Meaningful vs incidental committed changes", fontsize=9)
    fig.suptitle(REAL, fontsize=8)
    _save(fig, out / "06_07_attempted_committed_meaningful.png", idx,
          "attempted/committed/meaningful", "REAL", ["phase1_reference/rule_observations.jsonl"])

    # 8 validity
    fig, ax = plt.subplots(figsize=(6, 3.2))
    conds = sorted({t["condition"] for t in trials})
    for k, (key, val) in enumerate((("measurement_valid", "TRUE"),
                                    ("measurement_valid", "UNKNOWN"),
                                    ("observation_complete", "FALSE"))):
        ax.bar(np.arange(len(conds)) + 0.25 * (k - 1),
               [sum(t[key] == val for t in trials if t["condition"] == c) for c in conds],
               0.25, label=f"{key}={val}")
    ax.set_xticks(range(len(conds)), conds)
    ax.legend(fontsize=7)
    ax.set_title(f"8. Measurement validity and missingness — {REAL}", fontsize=8)
    _save(fig, out / "08_validity.png", idx, "validity", "REAL",
          ["phase1_reference/trials.jsonl"])

    # 9 synthetic error vs budget
    alloc = read(OUT / "bayesian_simulation/allocation_comparison.json", {})
    fig, ax = plt.subplots(figsize=(7, 3.4))
    rows = [r for r in alloc.get("summary", []) if r["estimator"] == "hierarchical"]
    if rows:
        scen = rows[0]["scenario"]
        for m in dict.fromkeys(r["method"] for r in rows):
            rr = sorted((r for r in rows if r["method"] == m and r["scenario"] == scen),
                        key=lambda r: r["budget"])
            ax.plot([r["budget"] for r in rr], [r["rmse"] for r in rr], "o-", label=m)
        ax.set_xlabel("additional trials (equal budget)")
        ax.set_ylabel("RMSE of Δ")
        ax.legend(fontsize=7)
        ax.set_title(f"9. Estimation error vs budget ({scen}) — {SYN}", fontsize=7)
    else:
        _na(ax, "run compare-allocation-baselines")
    _save(fig, out / "09_synthetic_error_vs_budget.png", idx, "error vs budget", "SYNTHETIC",
          ["bayesian_simulation/allocation_comparison.json"])

    # 10 synthetic calibration / coverage
    ev = read(OUT / "bayesian_simulation/posterior_evaluation.json", {})
    fig, ax = plt.subplots(figsize=(9, 3.6))
    srows = ev.get("summary", [])
    if srows:
        scen = sorted({r["scenario"] for r in srows})
        meths = list(dict.fromkeys(r["method"] for r in srows))
        for k, m in enumerate(meths):
            vals = [next((r["coverage95"] for r in srows if r["scenario"] == s and
                          r["method"] == m), np.nan) for s in scen]
            ax.bar(np.arange(len(scen)) + 0.2 * (k - 1.5), vals, 0.2, label=m)
        ax.axhline(0.95, color="k", lw=0.8, ls="--")
        ax.set_xticks(range(len(scen)), scen, rotation=45, ha="right", fontsize=7)
        ax.set_ylim(0.5, 1.02)
        ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.01, 1.0))
        ax.set_title(f"10. 95% credible-interval coverage of Δ — {SYN}", fontsize=7)
    else:
        _na(ax, "run simulate-bayesian")
    _save(fig, out / "10_synthetic_coverage.png", idx, "coverage", "SYNTHETIC",
          ["bayesian_simulation/posterior_evaluation.json"])

    # 11 throughput and cost
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.2))
    cost = list(csv.DictReader((ref / "computational_costs.csv").open())) \
        if (ref / "computational_costs.csv").exists() else []
    if cost and cost[0].get("status") == "MEASURED":
        c = cost[0]
        axs[0].bar(["requests/trial", "runtime s/trial"],
                   [float(c["requests_per_trial_mean"]), float(c["runtime_seconds_mean"])])
        axs[0].set_title("Qwen3-8B R4 (concurrency 1)", fontsize=9)
    else:
        _na(axs[0], "Qwen3-8B")
    _na(axs[1], "Qwen3-32B throughput (no real run)")
    fig.suptitle(f"11. Throughput and cost — {REAL}", fontsize=8)
    _save(fig, out / "11_throughput_cost.png", idx, "throughput/cost", "REAL",
          ["phase1_reference/computational_costs.csv"])
    write(out / "index.json", idx)
    return dict(out=str(out), figures=idx)
