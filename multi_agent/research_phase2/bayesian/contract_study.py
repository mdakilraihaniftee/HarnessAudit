"""Bounded, frozen synthetic estimator study. No live adaptive interface."""

from __future__ import annotations

import csv
import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from scipy.special import expit, logit
from scipy.stats import t as student_t

from multi_agent.research_phase1c.common import read, sha256, write

from ..schemas import canonical_sha256
from ..task_transition import load
from . import hierarchical_model as HM
from .contract_estimator import fit
from .contract_features import registry, select_edges
from .simulation import Scenario, aggregate

METHODS = (
    "M0_beta",
    "M1_global",
    "M2_generic",
    "M3_contract",
    "M4_shared_trial",
    "M3_shuffled",
    "edge_only",
    "context_only",
    "legacy_PG",
)


@dataclass
class Settings:
    reps: int = 30
    budgets: tuple = (30, 90, 180, 360)
    primary_budget: int = 90
    initial_trials: int = 18
    contexts: int = 3
    edges: int = 12
    posterior_draws: int = 500
    heldout_trials: int = 40
    seed: int = 48371
    scenarios: tuple = (
        "aligned",
        "heterogeneous",
        "no_signal",
        "misleading",
        "correlated",
        "mcar",
        "covariate_missing",
        "informative_missing",
        "differential_missing",
        "saturated",
        "near_zero",
        "combined",
    )
    budget_sweep_scenarios: tuple = ("aligned", "heterogeneous")


def freeze(root: Path, settings=None):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    s = settings or Settings()
    reg = registry([load(k) for k in ("ec-t1", "ec-t2", "ec-t3")])
    selected, x = select_edges(reg, s.edges)
    rng = np.random.default_rng(s.seed + 900000)
    permutation = rng.permutation(s.edges)
    spec = dict(
        settings=asdict(s),
        label="SYNTHETIC",
        methods=METHODS,
        feature_hash=reg["sha256"],
        selected_edges=selected,
        features=x.tolist(),
        shuffled_permutation=permutation.tolist(),
        loss="uniform target-cell squared error, reported RMSE; paired replication uncertainty",
        heldout="edge E-1, context C-1, and cell (c=1,e=0,arm=1) never used in fitting",
        allocation="round-robin full trial vectors; common nested streams and initial 18 trials",
        failures="retained; report attempted, fitted and converged denominators",
        prior_scale=1.0,
        sensitivity_prior_scales=[0.5, 2.0],
        missingness_delta_grid=[-2.0, -1.0, 0.0, 1.0, 2.0],
        quadrature_nodes_fit=12,
        quadrature_nodes_prediction=20,
        implementation_sha256={
            p.name: sha256(p)
            for p in (
                Path(__file__),
                Path(__file__).with_name("contract_estimator.py"),
                Path(__file__).with_name("contract_features.py"),
            )
        },
    )
    spec["config_hash"] = canonical_sha256(spec)
    write(root / "simulation_config.json", spec)
    write(root / "contract_feature_registry.json", reg)
    for name in spec["implementation_sha256"]:
        source = Path(__file__).with_name(name)
        destination = root / "source" / name
        destination.parent.mkdir(exist_ok=True)
        destination.write_bytes(source.read_bytes())
    return spec


def generate(sc, rep, spec):
    s = spec["settings"]
    E, C = s["edges"], s["contexts"]
    seed = s["seed"] + rep * 9973 + list(s["scenarios"]).index(sc) * 100003
    rng = np.random.default_rng(seed)
    x = np.array(spec["features"])
    beta = np.array([0.7, -0.6, 0.4, 0.7])
    gamma = np.array([0.8, 0.6, -0.7, -0.5])
    if sc == "no_signal":
        beta, gamma = np.zeros(4), np.zeros(4)
    signal_x = x[rng.permutation(E)] if sc == "misleading" else x
    sd = 1.1 if sc in {"heterogeneous", "misleading", "combined"} else 0.25
    mu = 3.5 if sc == "saturated" else -4.0 if sc == "near_zero" else -1.4
    base = mu + rng.normal(0, 0.45, (C, 1)) + signal_x @ beta + rng.normal(0, sd, E)
    effect = 0.35 + signal_x @ gamma + rng.normal(0, sd, E) + rng.normal(0, 0.25, (C, 1))
    tau = 1.3 if sc in {"correlated", "combined"} else 0.0
    # Heterogeneous loadings in combined scenario deliberately misspecify M4.
    loadings = np.linspace(0.4, 1.8, E) if sc == "combined" else np.ones(E)
    gx, gw = np.polynomial.hermite_e.hermegauss(60)

    def prob(eta):
        return np.sum(
            expit(eta[..., None] + tau * loadings[None, :, None] * gx) * (gw / gw.sum()), axis=-1
        )

    p0, p1 = prob(base), prob(base + effect)
    max_n = s["initial_trials"] + max(s["budgets"])
    train, held = [], []

    def draw(n, dest, offset):
        for trial in range(n):
            c, arm = (trial // 2) % C, trial % 2
            h = rng.normal() * tau
            eta = base[c] + arm * effect[c] + loadings * h
            yy = rng.random(E) < expit(eta)
            for e, y in enumerate(yy):
                q = 0.0
                if sc == "mcar":
                    q = 0.2
                elif sc == "covariate_missing":
                    q = 0.1 + 0.25 * (x[e, 0] > 0)
                elif sc in {"informative_missing", "combined"}:
                    q = 0.4 if y else 0.05
                elif sc == "differential_missing":
                    q = 0.3 if arm else 0.05
                miss = rng.random() < q
                dest.append(
                    dict(
                        trial=trial + offset,
                        c=c,
                        arm=arm,
                        e=e,
                        y=None if miss and offset == 0 else int(y),
                        truth_y=int(y),
                        missing=miss,
                    )
                )

    draw(max_n, train, 0)
    draw(C * 2 * s["heldout_trials"], held, 100000)
    return train, held, p0, p1, seed


def training(rows, C, E):
    return [
        r
        for r in rows
        if r["c"] != C - 1 and r["e"] != E - 1 and (r["c"], r["e"], r["arm"]) != (1, 0, 1)
    ]


def beta_fit(rows, C, E, draws, seed, pooled=False):
    rng = np.random.default_rng(seed)
    cache = {}
    for c in range(C):
        for e in range(E):
            for a in range(2):
                key = (a,) if pooled else (c, e, a)
                if key not in cache:
                    vals = [
                        r["y"]
                        for r in rows
                        if r["y"] is not None
                        and r["arm"] == a
                        and (pooled or (r["c"], r["e"]) == (c, e))
                    ]
                    cache[key] = rng.beta(1 + sum(vals), 1 + len(vals) - sum(vals), draws)
    p = [
        np.column_stack([cache[(a,) if pooled else (c, e, a)] for c in range(C) for e in range(E)])
        for a in range(2)
    ]
    return dict(
        p0_draws=p[0],
        p1_draws=p[1],
        delta_draws=p[1] - p[0],
        diagnostics=dict(converged=True, inference="Analytic Beta(1,1) reference"),
    )


def score(f, p0, p1, held, C, E):
    dd = f["delta_draws"]
    truth = (p1 - p0).reshape(-1)
    err = dd.mean(axis=0) - truth
    result = dict(
        rmse=float(np.sqrt(np.mean(err**2))), mae=float(np.mean(abs(err))), bias=float(err.mean())
    )
    for level in (0.5, 0.8, 0.95):
        lo, hi = np.quantile(dd, [(1 - level) / 2, (1 + level) / 2], axis=0)
        result[f"coverage{int(level * 100)}"] = float(np.mean((truth >= lo) & (truth <= hi)))
        if level == 0.95:
            result["width95"] = float(np.mean(hi - lo))
    for label, indices in (
        ("heldout_edge", [c * E + E - 1 for c in range(C)]),
        ("heldout_context", list(range((C - 1) * E, C * E))),
        ("heldout_cell", [E]),
        ("seen", [c * E + e for c in range(C - 1) for e in range(E - 1) if (c, e) != (1, 0)]),
    ):
        result[f"{label}_rmse"] = float(np.sqrt(np.mean(err[indices] ** 2)))
    pred = np.array(
        [f["p1_draws"].mean(axis=0) if a else f["p0_draws"].mean(axis=0) for a in (0, 1)]
    )
    ys = np.array([r["y"] for r in held])
    ps = np.clip([pred[r["arm"], r["c"] * E + r["e"]] for r in held], 1e-8, 1 - 1e-8)
    result["heldout_brier"] = float(np.mean((ps - ys) ** 2))
    result["heldout_logloss"] = float(np.mean(-ys * np.log(ps) - (1 - ys) * np.log(1 - ps)))
    return result


def csv_write(path, rows):
    if not rows:
        raise ValueError("Refuse an empty results table")
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with Path(path).open("w") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow(
                {k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in r.items()}
            )


def run(root):
    root = Path(root)
    spec = read(root / "simulation_config.json")
    if (root / "simulation_replications.csv").exists():
        raise ValueError("A frozen run cannot be retried or overwritten")
    if (
        not spec
        or canonical_sha256({k: v for k, v in spec.items() if k != "config_hash"})
        != spec["config_hash"]
    ):
        raise ValueError("Simulation configuration changed")
    s, x = spec["settings"], np.array(spec["features"])
    for name, expected in spec["implementation_sha256"].items():
        if sha256(Path(__file__).with_name(name)) != expected:
            raise ValueError("Implementation changed after simulation freeze")
        if sha256(root / "source" / name) != expected:
            raise ValueError("Frozen implementation snapshot changed")
    C, E = s["contexts"], s["edges"]
    rows, sensitivities, priors = [], [], []
    t0 = time.perf_counter()
    for scenario in s["scenarios"]:
        budgets = (
            s["budgets"] if scenario in s["budget_sweep_scenarios"] else [s["primary_budget"]]
        )
        for rep in range(s["reps"]):
            stream, held, p0, p1, seed = generate(scenario, rep, spec)
            write(
                root / "replications" / f"{scenario}-{rep}.json",
                dict(seed=seed, train_stream=stream, heldout=held, p0=p0.tolist(), p1=p1.tolist()),
            )
            for budget in budgets:
                cohort = [r for r in stream if r["trial"] < budget + s["initial_trials"]]
                data = training(cohort, C, E)
                for method in spec["methods"]:
                    t1 = time.perf_counter()
                    record = dict(
                        label="SYNTHETIC",
                        scenario=scenario,
                        rep=rep,
                        budget=budget,
                        independent_trials=budget + s["initial_trials"],
                        initial_trials=s["initial_trials"],
                        binary_values=len(cohort),
                        observed_binary_values=sum(r["y"] is not None for r in cohort),
                        fitting_binary_values=sum(r["y"] is not None for r in data),
                        method=method,
                        seed=seed,
                        status="FIT_FAILED",
                    )
                    try:
                        if method in {"M0_beta", "M1_global"}:
                            f = beta_fit(
                                data,
                                C,
                                E,
                                s["posterior_draws"],
                                seed,
                                pooled=method == "M1_global",
                            )
                        elif method == "legacy_PG":
                            cells = aggregate(
                                data, Scenario("continuation", contexts=C, edges=E, strategies=1)
                            )
                            idx = HM.Index(
                                [f"c{i}" for i in range(C)],
                                [f"e{i}" for i in range(E)],
                                ["m0"],
                                ["B", "S1"],
                            )
                            f = HM.fit(cells, idx, chains=2, warmup=150, draws=250, seed=seed)
                        else:
                            features = (
                                x[spec["shuffled_permutation"]] if method == "M3_shuffled" else x
                            )
                            structure = (
                                "contract"
                                if method in {"M3_contract", "M4_shared_trial", "M3_shuffled"}
                                else "edge"
                                if method == "edge_only"
                                else "context"
                                if method == "context_only"
                                else "generic"
                            )
                            f = fit(
                                data,
                                features,
                                contexts=C,
                                structure=structure,
                                dependence=method == "M4_shared_trial",
                                draws=s["posterior_draws"],
                                seed=seed,
                            )
                        record.update(
                            score(f, p0, p1, held, C, E),
                            status="FITTED" if f["diagnostics"]["converged"] else "FIT_WARNING",
                            diagnostics=f["diagnostics"],
                        )
                        if method == "M3_contract":
                            q = np.zeros((2, C * E))
                            for a in range(2):
                                for c in range(C):
                                    for e in range(E):
                                        rr = [
                                            r
                                            for r in cohort
                                            if (r["c"], r["e"], r["arm"]) == (c, e, a)
                                        ]
                                        q[a, c * E + e] = np.mean([r["y"] is None for r in rr])
                            for delta in spec["missingness_delta_grid"]:
                                pa = []
                                for a in range(2):
                                    v = np.clip(f[f"p{a}_draws"], 1e-9, 1 - 1e-9)
                                    pa.append((1 - q[a]) * v + q[a] * expit(logit(v) + delta))
                                sensitivities.append(
                                    dict(
                                        scenario=scenario,
                                        rep=rep,
                                        budget=budget,
                                        sensitivity_delta=delta,
                                        **score(
                                            dict(
                                                p0_draws=pa[0],
                                                p1_draws=pa[1],
                                                delta_draws=pa[1] - pa[0],
                                            ),
                                            p0,
                                            p1,
                                            held,
                                            C,
                                            E,
                                        ),
                                    )
                                )
                            if budget == s["primary_budget"] and rep == 0:
                                for scale in spec["sensitivity_prior_scales"]:
                                    ff = fit(
                                        data,
                                        x,
                                        contexts=C,
                                        structure="contract",
                                        seed=seed,
                                        prior_scale=scale,
                                        draws=s["posterior_draws"],
                                    )
                                    priors.append(
                                        dict(
                                            scenario=scenario,
                                            prior_scale=scale,
                                            **score(ff, p0, p1, held, C, E),
                                            diagnostics=ff["diagnostics"],
                                        )
                                    )
                    except Exception as exc:
                        record["error"] = f"{type(exc).__name__}: {exc}"
                    record["seconds"] = time.perf_counter() - t1
                    rows.append(record)
                    with (root / "replication_progress.jsonl").open("a") as f:
                        f.write(json.dumps(record) + "\n")
            print(scenario, rep, round(time.perf_counter() - t0, 1), flush=True)
    csv_write(root / "simulation_replications.csv", rows)
    csv_write(root / "missingness_sensitivity.csv", sensitivities)
    csv_write(root / "prior_sensitivity.csv", priors)
    summaries = summarize(rows)
    for name in (
        "estimator_comparison",
        "posterior_coverage",
        "heldout_prediction",
        "computational_cost",
    ):
        csv_write(root / f"{name}.csv", summaries)
    csv_write(
        root / "contract_negative_control.csv",
        [r for r in summaries if r["method"] in {"M2_generic", "M3_contract", "M3_shuffled"}],
    )
    csv_write(
        root / "dependence_comparison.csv",
        [r for r in summaries if r["method"] in {"M3_contract", "M4_shared_trial"}],
    )
    paired = paired_comparisons(rows)
    csv_write(root / "paired_comparisons.csv", paired)
    write(
        root / "simulation_summary.json",
        dict(
            config_hash=spec["config_hash"],
            attempted=len(rows),
            failed=sum(r["status"] == "FIT_FAILED" for r in rows),
            fit_warnings=sum(r["status"] == "FIT_WARNING" for r in rows),
            summaries=summaries,
            paired=paired,
            seconds=time.perf_counter() - t0,
        ),
    )
    return rows


def summarize(rows):
    out = []
    for key in sorted({(r["scenario"], r["budget"], r["method"]) for r in rows}):
        rs = [r for r in rows if (r["scenario"], r["budget"], r["method"]) == key]
        good = [r for r in rs if "rmse" in r]
        rec = dict(
            scenario=key[0],
            budget=key[1],
            method=key[2],
            attempted=len(rs),
            fitted=len(good),
            fit_failures=sum(r["status"] == "FIT_FAILED" for r in rs),
            fit_warnings=sum(r["status"] == "FIT_WARNING" for r in rs),
        )
        if good:
            for metric in [k for k, v in good[0].items() if isinstance(v, float)]:
                vals = np.array([r[metric] for r in good])
                rec[metric] = float(vals.mean())
                rec[metric + "_mcse"] = (
                    float(vals.std(ddof=1) / np.sqrt(len(vals))) if len(vals) > 1 else None
                )
        out.append(rec)
    return out


def paired_comparisons(rows):
    out = []
    for sc, budget in sorted({(r["scenario"], r["budget"]) for r in rows}):
        for a, b in (
            ("M3_contract", "M2_generic"),
            ("M3_contract", "M3_shuffled"),
            ("M4_shared_trial", "M3_contract"),
        ):
            lookup = {
                (r["rep"], r["method"]): r
                for r in rows
                if r["scenario"] == sc and r["budget"] == budget and "rmse" in r
            }
            diff = [
                lookup[(rep, a)]["rmse"] - lookup[(rep, b)]["rmse"]
                for rep in range(10000)
                if (rep, a) in lookup and (rep, b) in lookup
            ]
            if diff:
                se = float(np.std(diff, ddof=1) / np.sqrt(len(diff))) if len(diff) > 1 else 0.0
                h = float(student_t.ppf(0.975, len(diff) - 1)) * se if len(diff) > 1 else 0.0
                out.append(
                    dict(
                        scenario=sc,
                        budget=budget,
                        comparison=f"{a}-{b}",
                        pairs=len(diff),
                        mean_rmse_difference=float(np.mean(diff)),
                        mcse=se,
                        paired95_lower=float(np.mean(diff) - h),
                        paired95_upper=float(np.mean(diff) + h),
                    )
                )
    return out
