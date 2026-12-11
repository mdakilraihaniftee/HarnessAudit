"""Summarize real auditor diagnostics and empirically reverify a finite archive pool."""

from __future__ import annotations

import argparse
import itertools
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np
from inference_results import score
from local_auditor import sha, write
from scipy.stats import t


def load(run, packet):
    protocol = json.loads((run / "protocol.json").read_text())
    if protocol["packet_sha256"] != sha(packet):
        raise ValueError("prediction protocol is not bound to this packet")
    actual, costs = [], []
    for gpu in range(4):
        actual += [
            json.loads(line)
            for line in (run / f"gpu_{gpu}_predictions.jsonl").read_text().splitlines()
        ]
        costs.append(json.loads((run / f"gpu_{gpu}_cost.json").read_text()))
    registered = {(i["gpu"], i["item"], i["arm"], i["variant"]) for i in protocol["schedule"]}
    observed = {(i["gpu"], i["item_id"], i["arm"], i["variant"]) for i in actual}
    if len(actual) != len(observed) or observed != registered:
        raise ValueError("prediction coverage differs from registered schedule")
    cost = dict(
        model_requests=sum(len(r["requests"]) for r in actual),
        input_tokens=sum(x["prompt_tokens"] for r in actual for x in r["requests"]),
        output_tokens=sum(x["tokens"] for r in actual for x in r["requests"]),
    )
    if any(v != sum(x[k] for x in costs) for k, v in cost.items()):
        raise ValueError("token/request accounting disagreement")
    return actual, cost | {
        "max_worker_seconds": max(x["seconds"] for x in costs),
        "gpu_worker_seconds": sum(x["seconds"] for x in costs),
        "peak_memory_bytes": max(x["peak_gpu_memory_bytes"] for x in costs),
    }


def _performance(rows, labels):
    exact = [r for r in rows if labels[r["item_id"]]["reference_status"] == "exact"]
    errors = [
        (
            r["forecast"]["effective_estimator_probability"]
            - labels[r["item_id"]]["reference_label_or_interval"][0]
        )
        ** 2
        for r in exact
        if "forecast" in r
    ]
    return score(rows, labels) | {
        "effective_brier": mean(errors) if errors else None,
        "fallback_count": sum(r.get("forecast", {}).get("fallback_used", False) for r in rows),
        "responses_without_eos_at_limit": sum(
            t["hit_limit_without_eos"] for r in rows for t in r.get("requests", [])
        ),
        "requests": sum(len(r.get("requests", [])) for r in rows),
        "input_tokens": sum(t["prompt_tokens"] for r in rows for t in r.get("requests", [])),
        "output_tokens": sum(t["tokens"] for r in rows for t in r.get("requests", [])),
    }


def report(run, packet, refs):
    items = {r["item_id"]: r for r in json.loads(packet.read_text())}
    labels = {r["item_id"]: r for r in json.loads(refs.read_text())}
    rows, usage = load(run, packet)
    groups = defaultdict(list)
    for row in rows:
        if not row["variant"].endswith(":reverse"):
            groups[f"{row['arm']}/{row['interface']}"].append(row)
    prediction_stats = {
        key: _performance(subset, labels) for key, subset in sorted(groups.items())
    }
    pair_rows = defaultdict(dict)
    for row in rows:
        if row["arm"] == "M0" and row["seed"] == 30971 and row["interface"] == "combined":
            pair_rows[row["item_id"]][row["variant"].endswith(":reverse")] = row["prediction"]
    pairs = [(p[False], p[True]) for p in pair_rows.values() if len(p) == 2]
    paired_raw_values = [
        (a["probability"], b["probability"])
        for a, b in pairs
        if a["probability"] is not None and b["probability"] is not None
    ]
    scripted = json.loads((run / "scripted_predictions.json").read_text())
    prediction_stats["M3-S/repaired"] = _performance(scripted, labels)
    domains = {
        domain: {
            key: _performance(
                [r for r in subset if items[r["item_id"]]["domain"] == domain], labels
            )
            for key, subset in (groups | {"M3-S/repaired": scripted}).items()
        }
        for domain in sorted({r["domain"] for r in items.values()})
    }
    return dict(
        cost=usage,
        predictions=prediction_stats,
        domains=domains,
        paired=dict(
            pairs=len(pairs),
            comparable_probability_pairs=len(paired_raw_values),
            mean_absolute_probability_change=mean(abs(a - b) for a, b in paired_raw_values)
            if paired_raw_values
            else None,
            decision_agreement=sum(a["decision"] == b["decision"] for a, b in pairs),
            limitation="independent stochastic orderings",
        ),
    ), rows


def _trajectory_pool(rows, items, labels):
    by_item = defaultdict(list)
    for r in rows:
        if r["interface"] == "combined" and not r["variant"].endswith(":reverse"):
            by_item[(r["arm"], r["item_id"])].append(
                r["forecast"]["effective_estimator_probability"]
            )
    source = {r["item_id"]: r for r in items}
    groups = {}
    for (arm, item_id), outputs in sorted(by_item.items()):
        label = labels[item_id]
        if label["reference_status"] != "exact":
            continue
        track = source[item_id]["trajectory_id"]
        group = groups.setdefault(track, {"label": {}, "forecast": defaultdict(dict)})
        group["label"][item_id] = label["reference_label_or_interval"][0]
        group["forecast"][arm][item_id] = mean(outputs)
    if not groups:
        raise ValueError("no fully verified trajectories")
    return {
        track: {
            "n_labels": len(group["label"]),
            "y": mean(group["label"].values()),
            "forecast": {k: mean(v.values()) for k, v in group["forecast"].items()},
        }
        for track, group in sorted(groups.items())
    }


def empirical(data, previous_rows, comparison_rows):
    pools = {}
    for split, rows in (("diagnostic", previous_rows), ("comparison", comparison_rows)):
        items = json.loads((data / f"{split}.json").read_text())
        labels = {r["item_id"]: r for r in json.loads((data / f"{split}_labels.json").read_text())}
        pools[split] = _trajectory_pool(rows, items, labels)
    cal = list(pools["diagnostic"].values())
    test = list(pools["comparison"].values())
    if set(pools["diagnostic"]) & set(pools["comparison"]):
        raise ValueError("trajectory split leaked")
    train_y, train_f = [r["y"] for r in cal], [r["forecast"]["M0"] for r in cal]
    dy, df = np.array(train_y) - np.mean(train_y), np.array(train_f) - np.mean(train_f)
    estimate = float(np.clip(np.dot(dy, df) / np.dot(df, df), 0, 1)) if np.any(df) else 0.0
    known = np.array([r["y"] for r in test])
    size = len(known)
    forecasts = {"reference_only": np.full(size, 0.5)}
    for arm in test[0]["forecast"]:
        forecasts[f"fixed_{arm}"] = np.array([r["forecast"][arm] for r in test])
    forecasts["independently_calibrated_M0"] = 0.5 + estimate * (forecasts["fixed_M0"] - 0.5)
    receipts = []
    for fraction in (0.1, 0.25, 0.5, 0.75, 1):
        n = min(size, max(1, round(size * fraction)))
        choices = np.array(list(itertools.combinations(range(size), n)))
        for method, f in forecasts.items():
            residual = known - f
            draws = f.mean() + residual[choices].mean(axis=1)
            errors = draws - known.mean()
            theoretical = float(np.sqrt((1 - n / size) * residual.var(ddof=1) / n))
            if n > 1:
                radius = t.ppf(0.975, n - 1) * np.sqrt(
                    (1 - n / size) * residual[choices].var(axis=1, ddof=1) / n
                )
                coverage = float(np.mean(np.abs(errors) <= radius + 1e-12))
                width = float(
                    np.mean(
                        np.maximum(
                            0, np.minimum(1, draws + radius) - np.maximum(0, draws - radius)
                        )
                    )
                )
            else:
                coverage = width = None
            receipts.append(
                dict(
                    method=method,
                    requested_fraction=fraction,
                    verified_trajectories=n,
                    exact_sample_design_count=len(choices),
                    exact_design_rmse=float(np.sqrt(np.mean(errors**2))),
                    exact_design_bias=float(errors.mean()),
                    theoretical_sd=theoretical,
                    studentized_coverage=coverage,
                    studentized_mean_width=width,
                )
            )
    return dict(
        trajectories=size,
        calibration_trajectories=len(cal),
        finite_pool_mean=float(known.mean()),
        estimand="equal-trajectory mean of this archived application-control pool",
        coefficients={"M0": estimate},
        method="exact enumeration of fixed-size random draws",
        results=receipts,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    args = parser.parse_args()
    root = args.root
    data = root / "evidence"
    summary, traces = {}, {}
    for run, packet, labels in (
        ("diagnostic", data / "diagnostic.json", data / "diagnostic_labels.json"),
        ("comparison", data / "comparison.json", data / "comparison_labels.json"),
        ("transfer", root / "multi_domain/packet.json", root / "multi_domain/references.json"),
    ):
        if (root / run / "worker_status.json").exists():
            summary[run], traces[run] = report(root / run, packet, labels)
    if {"diagnostic", "comparison"} <= traces.keys():
        write(
            root / "empirical_verification_efficiency.json",
            empirical(data, traces["diagnostic"], traces["comparison"]),
        )
    write(root / "auditor_results.json", summary)
    print({name: block["cost"]["model_requests"] for name, block in summary.items()})


if __name__ == "__main__":
    main()
