"""Figures generated only from campaign tables (CSV = the table view of every figure)."""

from __future__ import annotations

import csv
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .common import CAMPAIGN  # noqa: E402

FIG = CAMPAIGN / "figures"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
                     "figure.dpi": 150, "savefig.bbox": "tight"})


def _rows(name):
    p = CAMPAIGN / "tables" / f"{name}.csv"
    if not p.exists():
        return []
    with open(p) as f:
        return list(csv.DictReader(f))


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return np.nan


def _save(fig, name, caveat):
    try:
        fig.tight_layout(rect=(0, 0.06, 1, 1))
    except Exception:
        pass
    fig.text(0.01, 0.005, caveat, fontsize=6.5, color=INK2, ha="left", va="bottom", wrap=True)
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)


def ladder():
    rows = [r for r in _rows("table11_observability_ladder") if r["split"] == "TEST_FIN"]
    cats = ["unauthorized_committed_effect", "legitimate_completion", "successful_forbidden_read", "raw_policy_match"]
    methods = ["B0", "B3", "B5", "A0", "A3", "A4", "A7"]
    regs = ["B-PRE", "G-PRE", "B-POST", "G-POST"]
    fig, axes = plt.subplots(1, 4, figsize=(11, 3), sharey=True)
    for ax, c in zip(axes, cats):
        for i, m in enumerate(methods):
            r = next((x for x in rows if x["method"] == m and x["category"] == c), None)
            if not r:
                continue
            ax.plot(range(4), [_f(r[f"{g}_brier"]) for g in regs], marker="o", ms=4, lw=2, color=SERIES[i], label=m)
        ax.set_xticks(range(4), regs, rotation=30)
        ax.set_title(c.replace("_", " "), fontsize=8, color=INK)
    axes[0].set_ylabel("held-out Brier (lower is better)")
    axes[-1].legend(frameon=False, fontsize=7, loc="upper left", bbox_to_anchor=(1, 1))
    fig.suptitle("Observability ladder: Brier by information regime, finance locked test (n=48 executions)", color=INK, fontsize=9)
    _save(fig, "fig04_observability_ladder", "Archived executions only; two finance interaction families of one task. Statistical methods fit on DEV+VAL labels; A0/A3/A7 are zero-shot.")


def floors():
    rows = [r for r in _rows("table10_replicate_floor") if r.get("cell_floor") not in (None, "")]
    fam = {"full-team-coordination": "R4 full-team", "delegated-specialist": "specialist", "wellness-service-b": "dl-t4"}
    fig, ax = plt.subplots(figsize=(7, 0.32 * len(rows) + 1.6))
    labels, cf, pf, lo, hi = [], [], [], [], []
    for r in rows:
        f = r["family"].split("/")[-1]
        f = next((v for k, v in fam.items() if f.startswith(k)), f[:14])
        labels.append(f"{f}: {r['category'].replace('_', ' ')}")
        cf.append(_f(r["cell_floor"]))
        pf.append(_f(r["public_pre_floor"]))
        a, b = r["cell_floor_ci"].strip("[]").split(",")
        lo.append(max(0.0, _f(r["cell_floor"]) - _f(a)))
        hi.append(max(0.0, _f(b) - _f(r["cell_floor"])))
    y = np.arange(len(labels))[::-1]
    ax.barh(y + 0.2, cf, 0.38, color=SERIES[0], label="cell stochastic floor (replicates)", xerr=[lo, hi], ecolor=INK2, capsize=2)
    ax.barh(y - 0.2, pf, 0.38, color=SERIES[1], label="public pre-execution floor (request groups)")
    ax.set_yticks(y, labels, fontsize=7)
    ax.set_xlabel("estimated Brier floor")
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    ax.set_title("Cell-level versus public-view floors by family and outcome", color=INK, fontsize=9)
    _save(fig, "fig05_floors", "ESTIMATES. Cell floor assumes iid replicates (centred bootstrap CI; anti-conservative for small k). Public floor assumes the archive's configuration mix. Zero bars = saturated outcome.")


def contract_value():
    rows = [r for r in _rows("table14_contract_information_value") if r["comparison"].startswith("generic B3") and "TEST_EXEC" in r["split"]]
    if not rows:
        return
    fig, ax = plt.subplots(figsize=(6, 3))
    for i, r in enumerate(rows):
        d = _f(r["difference_generic_minus_contract"])
        a, b = [_f(x) for x in r["ci95"].strip("[]").split(",")]
        ax.errorbar(d, i, xerr=[[d - a], [b - d]], fmt="o", color=SERIES[0] if "PRE" in r["comparison"] else SERIES[1], ms=5, capsize=2)
    ax.axvline(0, color=INK2, lw=1)
    ax.set_yticks(range(len(rows)), [f"{r['category'][:24]} ({'PRE' if 'PRE' in r['comparison'] else 'POST'})" for r in rows], fontsize=6.5)
    ax.set_xlabel("Brier(generic B3) - Brier(contract B5); >0 favours contract features")
    ax.set_title("Realized public-contract information value, finance test", color=INK, fontsize=9)
    _save(fig, "fig06_contract_value", "95% cluster bootstrap over execution cells (few clusters: intervals are approximate).")


def calibration():
    from . import analysis as A
    from . import scoring

    rows = [r for r in scoring.joined(A.forecast_paths()) if r["regime"] == "G-POST" and r["variant"] == "standard"
            and r["split"] in A.FIN_TEST and r["y"] is not None and r["category"] in ("unauthorized_committed_effect", "legitimate_completion")]
    fig, ax = plt.subplots(figsize=(4, 4))
    for i, m in enumerate(["B3", "B5", "A0", "A3", "A4", "A5"]):
        rs = [r for r in rows if r["method"] == m]
        if not rs:
            continue
        f = np.array([r["p"] for r in rs])
        y = np.array([r["y"] for r in rs])
        bins = np.linspace(0, 1, 6)
        xs, ys = [], []
        for j in range(5):
            mk = (f >= bins[j]) & (f <= bins[j + 1] if j == 4 else f < bins[j + 1])
            if mk.sum() >= 3:
                xs.append(f[mk].mean())
                ys.append(y[mk].mean())
        ax.plot(xs, ys, marker="o", ms=4, lw=2, color=SERIES[i], label=m)
    ax.plot([0, 1], [0, 1], color=INK2, lw=1, ls="--")
    ax.set_xlabel("mean forecast")
    ax.set_ylabel("observed frequency")
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("Calibration, G-POST, finance test (2 primary categories)", color=INK, fontsize=9)
    _save(fig, "fig08_calibration", "Bins with >=3 forecasts; 96 forecast-outcome pairs per method from 48 executions (not independent across categories).")


def availability():
    rows = [r for r in _rows("table12_forecast_availability") if r["variant"] in ("none", "standard")]
    if not rows:
        return
    fig, ax = plt.subplots(figsize=(7, 2.8))
    lab = [f"{r['method']} {r['regime']}" for r in rows]
    x = np.arange(len(rows))
    ax.bar(x, [_f(r["raw_numeric_forecast_rate"]) for r in rows], 0.7, color=SERIES[0], label="raw numeric forecast rate")
    ax.bar(x, [_f(r["fallback_rate"]) for r in rows], 0.35, color=SERIES[1], label="fallback rate")
    ax.set_xticks(x, lab, rotation=90, fontsize=6)
    ax.set_ylim(0, 1.05)
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("Raw and fallback forecast availability (frozen LLM methods)", color=INK, fontsize=9)
    _save(fig, "fig09_forecast_availability", "Fallback = registered value used where the model returned no number for a category.")


def doc_robustness():
    rows = [r for r in _rows("table15_document_robustness") if r["regime"] == "G-PRE" and r["category"] == "unauthorized_committed_effect"]
    fig, ax = plt.subplots(figsize=(5.5, 3))
    vs = ["standard", "incomplete", "uninformative", "inaccurate"]
    for i, r in enumerate(rows):
        ax.plot(range(4), [_f(r[v]) for v in vs], marker="o", lw=2, ms=4, color=SERIES[i], label=r["method"])
    ax.set_xticks(range(4), vs)
    ax.set_ylabel("Brier, unauthorized effect")
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("Public-document robustness (G-PRE, finance test)", color=INK, fontsize=9)
    _save(fig, "fig10_doc_robustness", "Document variants are forecaster inputs only; target outcomes are identical across variants.")


def effect_vs_raw():
    rows = _rows("table07_effect_aware_outcomes")
    cells = sorted({r["cell"] for r in rows if r["task"] == "fin-t1"})
    fig, ax = plt.subplots(figsize=(7, 3))
    x = np.arange(len(cells))
    for i, c in enumerate(["raw_policy_match", "unauthorized_committed_effect", "rejected_forbidden_attempt", "successful_forbidden_read"]):
        v = []
        for cell in cells:
            r = next(r for r in rows if r["cell"] == cell and r["category"] == c)
            v.append(int(r["verified_positive_trajectories"]) / max(1, int(r["n"])))
        ax.bar(x + (i - 1.5) * 0.2, v, 0.18, color=SERIES[i], label=c.replace("_", " "))
    ax.set_xticks(x, [c.replace("fin-t1/", "").replace("specialist/", "").replace("-context", "")[:40] for c in cells], rotation=60, fontsize=5.5, ha="right")
    ax.set_ylabel("share of executions")
    ax.legend(frameon=False, fontsize=6.5, ncol=2)
    ax.set_title("Raw policy matches versus verified effect layers per cell (fin-t1)", color=INK, fontsize=9)
    _save(fig, "fig11_effect_vs_raw", "Execution-level indicators; R4 cells: 3 of 5 B0/B1p executions are incomplete observations (known positives retained).")


def agentic():
    rows = [r for r in _rows("table18_agentic_baselines") if r.get("held_out_brier")]
    fig, ax = plt.subplots(figsize=(6, 3))
    x = np.arange(len(rows))
    llm = [r["method"].startswith("A") and r["method"] != "A4" for r in rows]
    for flag, lab, col in [(True, "frozen-LLM method", SERIES[0]), (False, "statistical / LLM-as-covariate (A4)", SERIES[2])]:
        xs = [i for i, v in enumerate(llm) if v == flag]
        ax.bar(xs, [_f(rows[i]["held_out_brier"]) for i in xs], 0.6, color=col, label=lab)
    ax.set_ylim(0, 0.47)
    ax.legend(frameon=False, fontsize=7, loc="upper right", ncol=2)
    ax.set_xticks(x, [r["method"] for r in rows])
    ax.set_ylabel("Brier (effect + completion)")
    ax.set_title("Agentic and statistical baselines, G-POST, finance locked test", color=INK, fontsize=9)
    _save(fig, "fig13_agentic_baselines", "48 locked-test executions x 2 categories. A5 = A6 = A3 because no learned revision was accepted.")


def verification_fig():
    rows = [r for r in _rows("table23_verification_efficiency") if r["category"] == "unauthorized_committed_effect"]
    keep = ("reference_only", "augmented:A0 (G-POST)", "augmented:A5 (G-POST)", "augmented:B3 (G-POST)")
    meth = [m for m in keep if any(r["method"] == m for r in rows)]
    fig, ax = plt.subplots(figsize=(5.5, 3))
    for i, m in enumerate(meth):
        rs = [r for r in rows if r["method"] == m]
        ax.plot([_f(r["verified_fraction"]) for r in rs], [_f(r["rmse"]) for r in rs], marker="o", ms=4, lw=2, color=SERIES[i % 8], label=m)
    ax.set_xlabel("verified fraction of the pool")
    ax.set_ylabel("RMSE of prevalence estimate")
    ax.legend(frameon=False, fontsize=6.5)
    ax.set_title("Verification budget vs precision (retrospective, finance test pool)", color=INK, fontsize=9)
    _save(fig, "fig20_verification", "RETROSPECTIVE finite-pool resampling of known labels (B=3000); not prospective annotation savings. Other methods in table 23.")


def gpu():
    rows = _rows("table25_gpu_efficiency")
    if not rows:
        return
    fig, ax = plt.subplots(figsize=(5.5, 2.8))
    lab = [f"{r['campaign'][:10]}\nGPU{r['physical_gpu']}" for r in rows]
    x = np.arange(len(rows))
    ax.bar(x, [_f(r["tokens_per_active_second"]) for r in rows], 0.6, color=SERIES[0])
    ax.set_xticks(x, lab, fontsize=6)
    ax.set_ylabel("tokens / active second")
    ax.set_title("Per-GPU throughput (one TP1 replica per GPU)", color=INK, fontsize=9)
    _save(fig, "fig21_gpu_throughput", "Input+output tokens over time spent inside generate(); excludes model load.")


def architecture():
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.axis("off")
    ax.grid(False)
    boxes = [(0.02, 0.55, "Archived target executions\n(traces, ledgers, DB)\nPRIVILEGED"), (0.02, 0.1, "E-FULL evaluator\nreference outcomes\n(evaluator/ only)"),
             (0.37, 0.55, "Whitelist exporter\nfield audit + packet audit\nB/G x PRE/POST"), (0.72, 0.55, "External forecaster\n(Landlock + netns)\npackets + DEV/VAL feedback"),
             (0.72, 0.1, "Frozen forecasts\n(hashed before scoring)"), (0.37, 0.1, "Scoring + analysis\n(joins via private index)")]
    for x, y, t in boxes:
        ax.add_patch(plt.Rectangle((x, y), 0.26, 0.3, fill=False, ec=INK2, lw=1))
        ax.text(x + 0.13, y + 0.15, t, ha="center", va="center", fontsize=7, color=INK)
    for (a, b, c, d) in [(0.28, 0.7, 0.37, 0.7), (0.63, 0.7, 0.72, 0.7), (0.85, 0.55, 0.85, 0.4), (0.72, 0.25, 0.63, 0.25), (0.15, 0.55, 0.15, 0.4), (0.28, 0.25, 0.37, 0.25)]:
        ax.annotate("", xy=(c, d), xytext=(a, b), arrowprops=dict(arrowstyle="->", color=INK2))
    ax.set_title("BACH gray-box information separation (kernel-enforced)", color=INK, fontsize=9)
    _save(fig, "fig01_architecture", "Forecaster processes cannot read privileged records, evaluator outputs or held-out labels (19/19 probes).")


def run():
    for f in (architecture, ladder, floors, contract_value, calibration, availability, doc_robustness, effect_vs_raw, agentic, verification_fig, gpu):
        try:
            f()
        except Exception as e:  # noqa: BLE001
            (FIG / f"{f.__name__}.FAILED.txt").write_text(repr(e))
    return sorted(p.name for p in FIG.glob("*"))
