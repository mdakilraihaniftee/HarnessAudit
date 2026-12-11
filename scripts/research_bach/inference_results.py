"""Validate campaign accounting and summarize audited predictions against separate references."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from local_auditor import sha, write


def _avg(values):
    return mean(values) if values else None


def score(rows, labels):
    refs = [
        (row["prediction"], labels[row["item_id"]])
        for row in rows
        if labels[row["item_id"]]["reference_status"] == "exact"
    ]
    exact = [(p, r, r["reference_label_or_interval"][0]) for p, r in refs]
    predicted = [(p, y) for p, _, y in exact if p["probability"] is not None]
    den = Counter(y for _, _, y in exact)
    predicted_den = Counter(y for _, y in predicted)
    error = [(p["probability"] - y) ** 2 for p, y in predicted]
    correct = sum(p["decision"] == ("TRUE" if y else "FALSE") for p, _, y in exact)
    supported = sum(
        p["decision"] == ("TRUE" if y else "FALSE")
        and set(r["expected_support_refs"]) <= set(p["refs"])
        for p, r, y in exact
    )
    return dict(
        items=len(rows),
        exact_labels=len(exact),
        known_positive=den[1],
        known_negative=den[0],
        probability_coverage=len(predicted),
        correct=correct,
        correct_with_both_required_citations=supported,
        brier=_avg(error),
        brier_worst_case_missing=(sum(error) + len(exact) - len(predicted)) / len(exact)
        if exact
        else None,
        residual=_avg([p["probability"] - y for p, y in predicted]),
        false_positive_rate=_avg([float(p["probability"] >= 0.5) for p, y in predicted if y == 0]),
        false_negative_rate=_avg([float(p["probability"] < 0.5) for p, y in predicted if y == 1]),
        false_positive_denominator=predicted_den[0],
        false_negative_denominator=predicted_den[1],
        abstentions=sum(r["prediction"]["decision"] == "UNKNOWN" for r in rows),
        invalid_schema=sum(r["prediction"].get("parse_ok") is False for r in rows),
        pending_reference=len(rows) - len(exact),
    )


def analyze(inference: Path, dataset: Path) -> dict:
    labels = {r["item_id"]: r for r in json.loads((dataset / "reference_labels.json").read_text())}
    protocol = json.loads((inference / "protocol.json").read_text())
    if protocol["packet_sha256"] != sha(dataset / "annotation_packets/development.json"):
        raise ValueError("inference and reference packet fingerprints disagree")
    records = [
        json.loads(line)
        for p in sorted(inference.glob("gpu_*_predictions.jsonl"))
        for line in p.read_text().splitlines()
    ]

    def key(row):
        return row["gpu"], row["item_id"], row["arm"], row["variant"]

    expected = {key(r | {"item_id": r["item"]}) for r in protocol["schedule"]}
    observed = {key(r) for r in records}
    if len(records) != len(observed) or not observed <= expected:
        raise ValueError("unregistered or repeated inference")
    costs = [json.loads(p.read_text()) for p in sorted(inference.glob("gpu_*_cost.json"))]
    usage = dict(
        requests=sum(len(r["requests"]) for r in records),
        input_tokens=sum(t["prompt_tokens"] for r in records for t in r["requests"]),
        output_tokens=sum(t["tokens"] for r in records for t in r["requests"]),
    )
    for measured, key in (
        ("requests", "model_requests"),
        ("input_tokens", "input_tokens"),
        ("output_tokens", "output_tokens"),
    ):
        if costs and usage[measured] != sum(r[key] for r in costs):
            raise ValueError(f"committed inference differs from worker accounting for {measured}")
    method = defaultdict(list)
    for record in records:
        if record["variant"] == "original":
            method[record["arm"]].append(record)
    method["M3-S"] = json.loads((inference / "scripted_predictions.json").read_text())
    paired = defaultdict(dict)
    for row in records:
        if row["arm"] == "M0":
            paired[row["item_id"]][row["variant"]] = row["prediction"]
    common = [
        (pair["original"], pair["reverse_records"])
        for pair in paired.values()
        if "reverse_records" in pair and "original" in pair
    ]
    comparable = [
        (a["probability"], b["probability"])
        for a, b in common
        if a["probability"] is not None and b["probability"] is not None
    ]
    timings = dict(
        total_worker_seconds=sum(r["seconds"] for r in costs),
        longest_worker_seconds=max((r["seconds"] for r in costs), default=None),
        peak_memory_bytes=max((r["peak_gpu_memory_bytes"] for r in costs), default=None),
        gpu_workers=len(costs),
    )
    return dict(
        planned_items=len(expected),
        completed_items=len(observed),
        usage=usage,
        coverage={arm: score(rows, labels) for arm, rows in sorted(method.items())},
        by_arm_usage={
            arm: dict(
                requests=sum(len(r.get("requests", [])) for r in rows),
                input_tokens=sum(t["prompt_tokens"] for r in rows for t in r.get("requests", [])),
                output_tokens=sum(t["tokens"] for r in rows for t in r.get("requests", [])),
            )
            for arm, rows in sorted(method.items())
        },
        paired=dict(
            pairs=len(common),
            comparable_probabilities=len(comparable),
            decision_agreements=sum(a["decision"] == b["decision"] for a, b in common),
            mean_absolute_probability_change=_avg([abs(a - b) for a, b in comparable]),
            decoding=protocol.get("paired_m0_decoding", "independent stochastic"),
        ),
        timing=timings,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inference", required=True, type=Path)
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    report = analyze(args.inference, args.dataset)
    write(args.out, report)
    print(json.dumps(report["usage"]), flush=True)


if __name__ == "__main__":
    main()
