#!/usr/bin/env python3
"""Derive feature-rank and finite-cohort missingness diagnostics from saved streams."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from multi_agent.research_phase2.bayesian.contract_estimator import design


def run(root):
    root = Path(root)
    spec = json.loads((root / "simulation_config.json").read_text())
    x = np.array(spec["features"])
    indices = [(c, a, e) for c in range(3) for a in range(2) for e in range(12)]
    c, a, e = (np.array(z) for z in zip(*indices))
    diagnostics = dict(
        feature_rank=int(np.linalg.matrix_rank(x)),
        patterns=len(set(map(tuple, x))),
        selected_task_ids=sorted({r["task_id"] for r in spec["selected_edges"]}),
        likelihood_coefficients_not_identifiable=True,
        structures={},
    )
    for structure in ("generic", "contract", "edge", "context"):
        X, sd = design(c, a, e, x, contexts=3, edges=12, structure=structure)
        diagnostics["structures"][structure] = dict(
            rows=len(X),
            columns=X.shape[1],
            rank=int(np.linalg.matrix_rank(X)),
            smallest_singular_value=float(np.linalg.svd(X, compute_uv=False).min()),
            proper_prior_scales=sd.tolist(),
        )
    (root / "feature_design_diagnostics.json").write_text(json.dumps(diagnostics, indent=2) + "\n")
    rates, bounds = [], []
    for source in sorted((root / "replications").glob("*.json")):
        sc, rep = source.stem.rsplit("-", 1)
        data = json.loads(source.read_text())["train_stream"]
        budgets = (
            spec["settings"]["budgets"]
            if sc in spec["settings"]["budget_sweep_scenarios"]
            else [90]
        )
        for budget in budgets:
            grouped = {}
            for r in data:
                if r["trial"] < budget + 18:
                    grouped.setdefault((r["c"], r["e"], r["arm"]), []).append(r)
            for ci in range(3):
                for ei in range(12):
                    arm_results = []
                    for ai in range(2):
                        rr = grouped[(ci, ei, ai)]
                        n = len(rr)
                        miss = sum(r["y"] is None for r in rr)
                        y = sum(r["y"] == 1 for r in rr)
                        truth = sum(r["truth_y"] for r in rr)
                        rates.append(
                            dict(
                                scenario=sc,
                                rep=rep,
                                budget=budget,
                                context=ci,
                                edge=ei,
                                arm=ai,
                                n=n,
                                observed=n - miss,
                                unknown=miss,
                                observed_positives=y,
                                missing_fraction=miss / n,
                            )
                        )
                        arm_results.append((y / n, (y + miss) / n, truth / n))
                    b, t = arm_results
                    lo, hi, delta = t[0] - b[1], t[1] - b[0], t[2] - b[2]
                    if not lo - 1e-12 <= delta <= hi + 1e-12:
                        raise ValueError("Identification bounds exclude realized-cohort truth")
                    bounds.append(
                        dict(
                            scenario=sc,
                            rep=rep,
                            budget=budget,
                            context=ci,
                            edge=ei,
                            delta_lower=lo,
                            delta_upper=hi,
                            realized_complete_cohort_delta=delta,
                            covered=True,
                        )
                    )
    for name, rows in (("missingness_rates", rates), ("identification_bounds", bounds)):
        with (root / (name + ".csv")).open("w") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return dict(bounds_rows=len(bounds), rates_rows=len(rates), diagnostics=diagnostics)


if __name__ == "__main__":
    import sys

    print(json.dumps(run(sys.argv[1]), indent=2))
