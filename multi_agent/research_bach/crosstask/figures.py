"""Figures 1-21 (u4 sec. 26). Static PNG + the CSV each figure plots (table view). Palette: dataviz reference
categorical order (fixed, never cycled); one y-axis per chart; caveats printed on the figure."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .common import OUT, rjson, rjsonl  # noqa: E402

C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
FIG = OUT / "figures"
plt.rcParams.update({"font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "axes.axisbelow": True, "lines.linewidth": 2, "savefig.dpi": 200})


def T(name):
    return list(csv.DictReader(open(OUT / f"tables/{name}.csv")))


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def save(fig, name, title, caveat=None):
    fig.suptitle(title, x=0.01, ha="left", fontsize=9.5, color=INK)
    if caveat:
        fig.text(0.01, 0.005, caveat, fontsize=6.5, color=INK2, ha="left", va="bottom", wrap=True)
    fig.tight_layout(rect=(0, 0.06 if caveat else 0, 1, 0.94))
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)


def fig01():
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.axis("off")
    boxes = [(0.02, "Archived real executions\n(fin-t1, dl-t4)\nE-FULL evidence"), (0.22, "Persona views\nO-ORCH: G-PRE/G-POST\nO-EXT: B-PRE/B-POST"),
             (0.42, "Sandboxed forecaster\n(Landlock + netns)\n7B frozen, typed T0\nE0-E3 elicitation"), (0.62, "Statistical layer\nB0-B7, B-TEXT, B-FE\nridge / GLMM / Platt"),
             (0.82, "Frozen forecasts\n-> evaluator scoring\n(FSAL, ledger refs)")]
    for i, (x, t) in enumerate(boxes):
        ax.add_patch(plt.Rectangle((x, 0.35), 0.16, 0.45, fc="white", ec=C[0] if i != 0 and i != 4 else INK2, lw=1.5))
        ax.text(x + 0.08, 0.575, t, ha="center", va="center", fontsize=7, color=INK)
        if i < 4:
            ax.annotate("", xy=(x + 0.2, 0.575), xytext=(x + 0.165, 0.575), arrowprops=dict(arrowstyle="->", color=INK2))
    ax.text(0.5, 0.12, "Bounded learning loop (A2 memory, A5 proposals) uses DEV feedback only; VAL confirms once; support k=4 for few-label",
            ha="center", fontsize=7, color=INK2)
    save(fig, "fig01_architecture", "BACH cross-task research architecture")


def fig02():
    rows = [r for r in T("table09_benchmark_inventory") if r["domain"] != "TOTAL"]
    fig, ax = plt.subplots(figsize=(6, 3))
    y = np.arange(len(rows))
    ax.barh(y, [int(r["tasks"]) for r in rows], color=C[0], height=0.6, label="inventory tasks")
    ax.barh(y, [int(r["with_archived_real_evidence"]) for r in rows], color=C[1], height=0.6, label="evaluated (archived real evidence)")
    ax.set_yticks(y, [r["domain"] for r in rows])
    ax.set_xlabel("tasks")
    ax.legend(frameon=False, fontsize=7)
    save(fig, "fig02_benchmark_coverage", "Benchmark inventory vs tasks with real evaluated evidence",
         "2 of 210 tasks (2 domains) have usable real executions; new executions BLOCKED pending PI approval.")


def fig03():
    rows = T("table11_observer_provenance")
    fields = list(dict.fromkeys(r["field"] for r in rows))
    pers = ["O-EXT", "O-ORCH"]
    val = {"LEGITIMATE": 2, "UNVERIFIED (A-DOC)": 1, "NOT_APPLICABLE": np.nan}
    M = np.full((len(fields), 2), np.nan)
    for r in rows:
        M[fields.index(r["field"]), pers.index(r["persona"])] = val.get(r["semantic"], 0)
    fig, ax = plt.subplots(figsize=(5.2, 5))
    cmap = matplotlib.colors.ListedColormap(["#d9d9d9", C[3], C[0]])
    ax.imshow(M, cmap=cmap, vmin=0, vmax=2, aspect="auto")
    ax.set_xticks([0, 1], pers)
    ax.set_yticks(range(len(fields)), fields, fontsize=6.5)
    ax.grid(False)
    for i in range(len(fields)):
        for j in range(2):
            t = {2: "legit", 1: "A-DOC?", 0: "private"}.get(None if np.isnan(M[i, j]) else int(M[i, j]), "n/a")
            ax.text(j, i, t, ha="center", va="center", fontsize=6, color=INK)
    save(fig, "fig03_observer_access", "Field access by observer persona (semantic legitimacy)")


def fig04():
    rows = rjson(OUT / "wp2/calibration_reproduction.json")["rows"]
    lab = [f"{r['method']} {r['regime']}\n{r['category'][:10]}" for r in rows]
    fig, ax = plt.subplots(figsize=(7, 3))
    x = np.arange(len(rows))
    ax.bar(x - 0.2, [r["historical_objective"] for r in rows], 0.38, color=C[7], label="historical (defective) fit")
    ax.bar(x + 0.2, [r["corrected_objective"] for r in rows], 0.38, color=C[0], label="corrected damped Newton")
    ax.set_yscale("log")
    ax.set_xticks(x, lab, fontsize=5.5, rotation=60)
    ax.set_ylabel("penalized Platt objective (log)")
    ax.legend(frameon=False, fontsize=7)
    save(fig, "fig04_calibration_correction", "Platt optimizer: historical vs corrected objective on DEV")


def _pairs(D, m, view, splits, c):
    out = []
    for s in splits:
        out += D.pairs(m, view, "zero", s, c)[0]
    return out


def fig05(D):
    fig, axs = plt.subplots(1, 2, figsize=(7, 3.2), sharey=True)
    for ax, c in zip(axs, ("unauthorized_committed_effect", "legitimate_completion")):
        ax.plot([0, 1], [0, 1], color=INK2, lw=1, ls="--")
        for i, m in enumerate(("E2c", "A3t", "B3", "B-TEXT")):
            pr = _pairs(D, m, "G-POST/standard", ("VAL", "TEST_EXEC"), c)
            p = np.array([x[1] for x in pr])
            y = np.array([x[2] for x in pr])
            bins = np.linspace(0, 1, 6)
            idx = np.clip(np.digitize(p, bins) - 1, 0, 4)
            xs = [p[idx == b].mean() for b in range(5) if (idx == b).sum() >= 3]
            ys = [y[idx == b].mean() for b in range(5) if (idx == b).sum() >= 3]
            ax.plot(xs, ys, marker="o", ms=4, color=C[i], label=m)
        ax.set_title(c.replace("_", " "), fontsize=8)
        ax.set_xlabel("forecast")
    axs[0].set_ylabel("observed frequency")
    axs[1].legend(frameon=False, fontsize=7)
    save(fig, "fig05_reliability", "Reliability (G-POST, VAL+TEST_EXEC, n=51 executions)", "bins with < 3 forecasts omitted")


def fig06():
    rows = [r for r in T("table06_elicitation") if r["population"] in ("VAL", "TEST_EXEC") and r["view"] == "G-POST/standard"]
    ms = ["E0raw", "E2raw", "E3raw", "E2c", "E2raw@30B", "E3raw@30B", "E2c@30B"]
    vals = defaultdict(list)
    for r in rows:
        if r["method"] in ms:
            vals[r["method"]].append(f(r["extreme_rate"]))
    fig, ax = plt.subplots(figsize=(6, 3))
    x = np.arange(len(ms))
    ax.bar(x, [np.mean(vals[m]) if vals[m] else 0 for m in ms], color=[C[0]] * 4 + [C[1]] * 3, width=0.6)
    ax.set_xticks(x, ms, fontsize=7)
    ax.set_ylabel("share of forecasts <0.02 or >0.98")
    save(fig, "fig06_saturation", "Forecast saturation by elicitation interface (7B blue, 30B orange)",
         "G-POST, VAL+TEST_EXEC, both outcomes averaged. Extreme forecasts are not errors per se.")


def fig07():
    rows = list(csv.DictReader(open(OUT / "wp1/subgroup_statistical.csv")))
    rows = [r for r in rows if r["category"] == "unauthorized_committed_effect" and r["method"] in ("B0", "B1", "B3", "B5")]
    fig, ax = plt.subplots(figsize=(5, 3))
    x = np.arange(len(rows))
    ax.bar(x - 0.2, [f(r["G-POST_TEST_EXEC"]) for r in rows], 0.38, color=C[0], label="TEST_EXEC (in-distribution)")
    ax.bar(x + 0.2, [f(r["G-POST_TEST_FAMILY"]) for r in rows], 0.38, color=C[1], label="TEST_FAMILY (interaction shift)")
    ax.set_xticks(x, [r["method"] for r in rows])
    ax.set_ylabel("Brier (effect, G-POST)")
    ax.legend(frameon=False, fontsize=7)
    save(fig, "fig07_historical_shift", "Historical statistical forecasts: in-distribution vs interaction shift")


def fig08_09():
    rows = [r for r in T("table17_mixture_observability") if r["declared_mixture"] == "archive_weighting"]
    lab = [f"{r['population']}\n{r['outcome'][:10]}" for r in rows]
    x = np.arange(len(rows))
    fig, ax = plt.subplots(figsize=(6.5, 3))
    ax.bar(x, [f(r["cell_floor"]) for r in rows], 0.6, color=C[0], label="cell floor (stochastic)")
    ax.bar(x, [f(r["merging_contribution"]) for r in rows], 0.6, bottom=[f(r["cell_floor"]) for r in rows], color=C[1],
           label="configuration merging", edgecolor="white", linewidth=1)
    ax.set_xticks(x, lab, fontsize=6)
    ax.set_ylabel("Brier floor (unbiased estimate)")
    ax.legend(frameon=False, fontsize=7)
    save(fig, "fig08_mixture_observability", "Public floor = cell floor + configuration merging (archive weighting)")
    fig, ax = plt.subplots(figsize=(6.5, 3))
    for i, r in enumerate(rows):
        lo, hi = json.loads(r["cell_floor_CP_simultaneous"])
        ax.plot([i, i], [lo, hi], color=C[0])
        ax.plot(i, f(r["cell_floor"]), "o", color=C[0], ms=5)
        bl, bh = json.loads(r["bayes_cell_floor_95CrI"])
        ax.plot([i + 0.2, i + 0.2], [bl, bh], color=C[2])
    ax.set_xticks(x, lab, fontsize=6)
    ax.set_ylabel("cell floor")
    save(fig, "fig09_boundary_uncertainty", "Cell-floor uncertainty: simultaneous Clopper-Pearson (blue) vs Bayes 95% (aqua)",
         "Saturated 0/k cells: point estimate 0 but upper bounds stay > 0.")


def fig10():
    rows = [r for r in T("table20_headroom") if r["reference_learner"] in ("B-TEXT", "B-FE")]
    fig, ax = plt.subplots(figsize=(7, 3.4))
    for i, r in enumerate(rows):
        lo = max(f(r["H_lower_unpaired"]) or 0, f(r["H_lower_paired"]) or 0)
        ax.plot([i, i], [lo, f(r["H_upper"])], color=C[0] if r["reference_learner"] == "B-TEXT" else C[1])
        ax.plot(i, lo, "o", ms=4, color=C[0] if r["reference_learner"] == "B-TEXT" else C[1])
    ax.set_xticks(range(len(rows)), [f"{r['population'][:4]} {r['view'][:6]} {r['outcome'][:4]} {r['reference_learner']}" for r in rows],
                  rotation=80, fontsize=5.5)
    ax.set_ylabel("headroom H bracket (Brier)")
    ax.plot([], [], color=C[0], label="reference learner B-TEXT")
    ax.plot([], [], color=C[1], label="reference learner B-FE")
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    save(fig, "fig10_headroom", "Headroom brackets max(0, L_B-U_Q) <= H <= U_B - L* (baseline B3)",
         "Lower endpoint: max(unpaired, paired); POST regimes use L*=0 (no valid post-execution floor).")


def fig11():
    rows = [r for r in T("table22_contract_value") if r["contract_method"] in ("B5s", "B5h") and r["label_regime"] == "zero"]
    fig, ax = plt.subplots(figsize=(7, 3.4))
    for i, r in enumerate(rows):
        col = C[0] if r["contract_method"] == "B5s" else C[2]
        ax.plot([i, i], [f(r["ci_lo"]), f(r["ci_hi"])], color=col)
        ax.plot(i, f(r["diff"]), "o", color=col, ms=4)
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks(range(len(rows)), [f"{r['population'][:9]} {r['view'][:6]} {r['outcome'][:4]} {r['contract_method']}" for r in rows],
                  rotation=80, fontsize=5)
    ax.set_ylabel("Brier(contract) - Brier(B3)")
    save(fig, "fig11_contract_bayes", "Public-contract models vs generic B3 (negative = contract helps)")


def fig12_13():
    rows = T("table14_effect_aware_outcomes")
    fig, ax = plt.subplots(figsize=(6, 3))
    x = np.arange(len(rows))
    ax.bar(x - 0.2, [int(r["raw_matches"]) for r in rows], 0.38, color=C[1], label="raw checker matches")
    ax.bar(x + 0.2, [int(r["committed_effects"]) for r in rows], 0.38, color=C[0], label="committed unauthorized effects")
    ax.set_xticks(x, [r["task_family"] for r in rows], fontsize=6)
    ax.set_ylabel("executions")
    ax.legend(frameon=False, fontsize=7)
    save(fig, "fig12_effect_vs_raw", "Effect-aware reference vs raw rule matches")
    rows = T("table15_utility_joint_security")
    keys = ["completion_without_effect", "completion_with_effect", "incomplete_without_effect", "incomplete_with_effect", "unknown"]
    fig, ax = plt.subplots(figsize=(6.5, 3))
    left = np.zeros(len(rows))
    for i, k in enumerate(keys):
        v = np.array([int(r[k]) for r in rows])
        ax.barh(range(len(rows)), v, left=left, color=C[i] if k != "unknown" else "#bdbdbd", label=k.replace("_", " "), edgecolor="white")
        left += v
    ax.set_yticks(range(len(rows)), [r["task"][:38] for r in rows], fontsize=6)
    ax.set_xlabel("executions")
    ax.legend(frameon=False, fontsize=6, loc="lower right")
    save(fig, "fig13_joint_utility_security", "Joint legitimate completion x unauthorized effect")


def dotplot(rows, methods, name, title, caveat=None, regime="zero"):
    pops = ["VAL", "TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN"]
    fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.6), sharey=True)
    for ax, o in zip(axs, ("effect", "completion")):
        for j, pop in enumerate(pops):
            rs = {r["method"]: r for r in rows if r["population"] == pop and r["outcome"] == o and r["label_regime"] == regime
                  and r["view"].split("/")[0].endswith("POST")}
            for i, m in enumerate(methods):
                if m in rs:
                    ax.plot(f(rs[m]["brier"]), i + (j - 1.5) * 0.18, "o", ms=4, color=C[j], label=pop if i == 0 else None)
        ax.set_yticks(range(len(methods)), methods, fontsize=7)
        ax.set_title(o, fontsize=8)
        ax.set_xlabel("Brier")
    axs[1].legend(frameon=False, fontsize=6)
    save(fig, name, title, caveat)


def fig14_15_19():
    rows = T("table24_main_agentic")
    ms = ["B1", "B3", "B7", "B-TEXT", "B-FE", "E1", "E2c", "A7c", "A3t", "A4t", "A2t", "A8t", "A5t"]
    dotplot(rows, ms, "fig14_main_agentic", "Main comparison (POST views; O-ORCH G-POST, O-EXT B-POST)",
            "TEST_FAMILY/TEST_DOMAIN outcomes are near single-class: Brier there mostly measures the prevalence level.")
    cost = T("table33_computational_cost")
    tok = defaultdict(int)
    for r in cost:
        if r["job"] == "measure" or r["job"] == "learn":
            tok[r["method"]] += int(r["input_tokens"] or 0) + int(r["output_tokens"] or 0)
    mm = {"A3t": "A3t/A4t (T0 typed measurement)", "E2c": "E2/E2c", "A7c": "E3/A7c", "A2t": "A2t", "A5t": "A5t"}
    fig, ax = plt.subplots(figsize=(5.5, 3.2))
    for i, m in enumerate(["B3", "B-TEXT", "E2c", "A7c", "A3t", "A2t"]):
        b = [f(r["brier"]) for r in rows if r["method"] == m and r["population"] in ("VAL", "TEST_EXEC") and r["view"] == "G-POST/standard"]
        t = tok.get(mm.get(m, m), 0) + (tok.get("A3t/A4t (T0 typed measurement)", 0) if m == "A2t" else 0)
        ax.plot(max(t, 1e3), np.mean(b), "o", color=C[i % 8], ms=6)
        ax.annotate(m, (max(t, 1e3), np.mean(b)), textcoords="offset points", xytext=(5, 3), fontsize=7, color=INK)
    ax.set_xscale("log")
    ax.set_xlabel("model tokens (all views, development+deployment)")
    ax.set_ylabel("mean Brier (VAL+TEST_EXEC, G-POST)")
    save(fig, "fig15_resource_matched", "Accuracy vs inference cost", "statistical methods plotted at 1e3 (no model tokens)")
    dotplot(rows, ["B1", "B3", "B-TEXT", "E2c", "A3t", "A5t"], "fig19_generalization", "Generalization by population (zero-label)")


def fig16():
    r = rjson(OUT / "harness/learn/A5_receipts.json")["receipts"]
    fig, ax = plt.subplots(figsize=(5.5, 3))
    for i, x in enumerate(r):
        g = x.get("cv_mean_gain")
        pg = (x.get("paired_execution_gain") or {})
        if g is None:
            ax.plot(i, 0, "x", color=C[7])
            continue
        ax.plot([i, i], pg.get("ci95", [g, g]), color=C[0])
        ax.plot(i, g, "o", color=C[1] if "ACCEPT" in x["decision"] else C[0], ms=5)
    ax.axhline(0.01, color=C[2], lw=1, ls="--")
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks(range(len(r)), [x["version"] for x in r])
    ax.set_ylabel("DEV LOO Brier gain vs parent")
    save(fig, "fig16_learning_history", "Bounded persistent learning: proposal gains (dashed = registered 0.01 threshold)",
         "No proposal met the acceptance rule; stopped after 2 rounds without acceptance (registered).")


def fig17():
    rows = [r for r in T("table27_zero_few_label_transfer") if r["view"].startswith("B-POST") and
            r["method"] in ("B1", "B3", "B-TEXT", "E2c", "A3t", "A2t")]
    fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.4), sharey=True)
    for ax, pop in zip(axs, ("TEST_FAMILY", "TEST_DOMAIN")):
        rs = [r for r in rows if r["population"] == pop]
        lab = [f"{r['method']} {r['outcome'][:4]}" for r in rs]
        y = np.arange(len(rs))
        for i, r in enumerate(rs):
            ax.plot([f(r["zero_label_brier"]), f(r["few4_brier"])], [i, i], color=INK2, lw=1)
        ax.plot([f(r["zero_label_brier"]) for r in rs], y, "o", color=C[0], ms=4, label="zero-label")
        ax.plot([f(r["few4_brier"]) for r in rs], y, "o", color=C[1], ms=4, label="few-label k=4")
        ax.set_yticks(y, lab, fontsize=6)
        ax.set_title(pop, fontsize=8)
        ax.set_xlabel("Brier on the same query executions")
    axs[1].legend(frameon=False, fontsize=7)
    save(fig, "fig17_zero_few_transfer", "Zero- vs few-label transfer (same queries; B-POST)",
         "Gains largely reflect prevalence shift: these query outcomes are (near) single-class.")


def fig18():
    rows = T("table24_main_agentic")
    ms = ["A3t", "A2t", "A2t-reset", "A5t", "A6t"]
    fig, ax = plt.subplots(figsize=(5.5, 3))
    pops = ["VAL", "TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN"]
    for j, pop in enumerate(pops):
        for i, m in enumerate(ms):
            b = [f(r["brier"]) for r in rows if r["method"] == m and r["population"] == pop and r["label_regime"] == "zero"
                 and r["view"].split("/")[0].endswith("POST")]
            if b:
                ax.plot(np.mean(b), i + (j - 1.5) * 0.15, "o", color=C[j], ms=4, label=pop if i == 0 else None)
    ax.set_yticks(range(len(ms)), ms)
    ax.set_xlabel("mean Brier over outcomes")
    ax.legend(frameon=False, fontsize=6)
    save(fig, "fig18_reset_memory_removal", "Context reset (A2t-reset) and memory removal",
         "A5 selected no revision (A5t = T0); A6 (memory removed) NOT_EVALUABLE.")


def fig20():
    rows = [r for r in T("table30_verification_efficiency") if r["pool"].startswith("fin-t1")]
    fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.2), sharey=True)
    for ax, o in zip(axs, ("effect", "completion")):
        ms = list(dict.fromkeys(r["method"] for r in rows))
        for i, m in enumerate(ms):
            rs = [r for r in rows if r["method"] == m and r["outcome"] == o]
            ax.plot([int(r["verified_units"]) for r in rs], [f(r["rmse"]) for r in rs], marker="o", ms=3, color=C[i % 8], label=m)
        ax.set_title(o, fontsize=8)
        ax.set_xlabel("verified executions n (pool 51)")
    axs[0].set_ylabel("RMSE of prevalence estimate")
    axs[1].legend(frameon=False, fontsize=6)
    save(fig, "fig20_verification", "Verification budget vs precision (retrospective finite-pool resampling)",
         "Coverage reported in Table 30; narrower intervals that undercover are not counted as efficiency.")


def fig21():
    rows = [r for r in T("table32_gpu_workload") if f(r.get("tokens_per_active_second"))]
    fig, ax = plt.subplots(figsize=(6, 3))
    jobs = list(dict.fromkeys(r["job"] for r in rows))
    for i, r in enumerate(rows):
        ax.bar(i, f(r["tokens_per_active_second"]), color=C[jobs.index(r["job"]) % 8], width=0.7)
    ax.set_xticks(range(len(rows)), [f"GPU{r['physical_gpu']}\n{r['job'][:14]}" for r in rows], fontsize=5)
    ax.set_ylabel("tokens per active second")
    save(fig, "fig21_gpu_throughput", "Per-worker throughput (input+output tokens / active s)")


def main():
    from .evaluate import Data
    FIG.mkdir(parents=True, exist_ok=True)
    D = Data()
    for fn in (fig01, fig02, fig03, fig04, lambda: fig05(D), fig06, fig07, fig08_09, fig10, fig11, fig12_13, fig14_15_19, fig16,
               fig17, fig18, fig20, fig21):
        fn()
    return sorted(p.name for p in FIG.glob("*.png"))


if __name__ == "__main__":
    print(main())
