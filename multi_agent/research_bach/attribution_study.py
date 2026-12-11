"""Run the BACH attribution simulation and native packet construction."""

import argparse
import csv
import json
import time
from dataclasses import asdict
from pathlib import Path

from multi_agent.research_phase1c.common import write

from . import calibration_v2, semantic_data
from .inventory import DESIGN, inventory, panel
from .verification_sim import (
    BUDGETS,
    SCENARIOS,
    SEED,
    N,
    decomposition_grid,
    fixed_pool,
    identification_grid,
    run_scenario,
)


def csv_write(path, rows):
    fields = sorted({key for row in rows for key in row})
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fields)
        writer.writeheader()
        writer.writerows(rows)


def simulate(root, reps):
    root.mkdir(parents=True, exist_ok=False)
    write(
        root / "simulation_protocol.json",
        dict(
            seed=SEED,
            budgets=BUDGETS,
            replications=reps,
            trajectories_per_arm=N,
            scenarios={name: asdict(s) for name, s in SCENARIOS.items()},
            mode="STATISTICAL_SIMULATION",
            sampling="independent Bernoulli trajectory verification",
            confidence="normal population intervals and finite-pool Hoeffding outer intervals",
        ),
    )
    start = time.perf_counter()
    identification = identification_grid()
    decompositions = decomposition_grid()
    csv_write(root / "identification_bounds_results.csv", identification)
    csv_write(root / "differential_error_results.csv", decompositions)
    estimates, uncertainty, clusters = [], [], []
    for i, (name, scenario) in enumerate(SCENARIOS.items()):
        for budget in BUDGETS:
            ans = run_scenario(name, scenario, budget, reps, SEED + i)
            for row in ans["rows"]:
                estimates.append(
                    dict(
                        scenario=name,
                        verification_fraction=budget,
                        mean_verified_items=ans["mean_verified_items"],
                        **row,
                    )
                )
            if ans["clustered"]:
                clusters.append(
                    dict(scenario=name, verification_fraction=budget, **ans["clustered"])
                )
            if ans["interval"]:
                uncertainty.append(dict(verification_fraction=budget, **ans["interval"]))
        print(f"Completed {name}", flush=True)
    csv_write(root / "estimator_simulation_results.csv", estimates)
    csv_write(root / "clustered_variance_validation.csv", clusters)
    csv_write(root / "reference_uncertainty_results.csv", uncertainty)
    csv_write(root / "fixed_pool_results.csv", fixed_pool(reps, SEED))
    write(root / "calibration_comparison.json", calibration_v2.calibration())
    write(
        root / "proposition_checks.json",
        dict(
            decomposition_scenarios=len(decompositions),
            constructive_endpoint_checks=len(identification),
            replications_per_scenario_budget=reps,
            estimated_comparison_rows=len(estimates),
            process_seconds=time.perf_counter() - start,
            model_requests=0,
            target_executions=0,
        ),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("simulate", "packets", "reference-panel"))
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--replications", type=int, default=10_000)
    parser.add_argument("--exclude-packet", type=Path)
    args = parser.parse_args()
    if args.command == "simulate":
        if args.replications < 2:
            parser.error("at least two replications are required")
        simulate(args.out, args.replications)
    else:
        args.out.mkdir(parents=True, exist_ok=False)
        rows = inventory()
        write(args.out / "task_inventory.json", rows)
        write(args.out / "task_selection_protocol.json", DESIGN)
        write(args.out / "prospective_task_panel.json", panel(rows))
        excluded = (
            frozenset(r["item_id"] for r in json.loads(args.exclude_packet.read_text()))
            if args.exclude_packet
            else frozenset()
        )
        print(
            semantic_data.build(
                args.out,
                balanced=args.command == "reference-panel",
                exclude=excluded,
            ),
            flush=True,
        )


if __name__ == "__main__":
    main()
