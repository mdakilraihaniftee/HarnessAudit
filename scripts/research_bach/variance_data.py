"""Build trajectory-disjoint development splits from existing BACH evidence."""

import argparse
import json
from collections import Counter
from pathlib import Path

from local_auditor import sha, write


def split(prior, out):
    out.mkdir(parents=True, exist_ok=False)
    items = {}
    labels = {}
    for name in ("semantic", "reference_panel", "repair_panel"):
        source = prior / name
        for item in json.loads((source / "annotation_packets/development.json").read_text()):
            items[item["item_id"]] = item
        for label in json.loads((source / "reference_labels.json").read_text()):
            labels[label["item_id"]] = label
    all_clusters = {i["trajectory_id"] for i in items.values()}
    # The prior balanced panel fixes six disjoint negative-reference clusters.
    reference_panel = json.loads((prior / "reference_panel/reference_labels.json").read_text())
    negative_clusters = sorted(
        {
            items[i["item_id"]]["trajectory_id"]
            for i in reference_panel
            if i["reference_label_or_interval"] == [0, 0]
        }
    )
    others = sorted(all_clusters - set(negative_clusters))
    diagnostic = set(negative_clusters[::2] + others[::2])
    comparison = all_clusters - diagnostic
    assignments = {}
    for name, groups in (("diagnostic", diagnostic), ("comparison", comparison)):
        available = sorted(
            (i for i in items.values() if i["trajectory_id"] in groups), key=lambda i: i["item_id"]
        )
        by_truth = [
            [
                i
                for i in available
                if labels[i["item_id"]]["reference_label_or_interval"] == [value, value]
            ]
            for value in (0, 1)
        ]
        n = min(map(len, by_truth))
        app = [i for arm in by_truth for i in arm[: min(n, 6)]]
        semantic = [i for i in available if i["verification_channel"] == "semantic"][:12]
        selected = app + semantic
        write(out / f"{name}.json", selected)
        write(out / f"{name}_labels.json", [labels[i["item_id"]] for i in selected])
        counts = Counter(i["verification_channel"] for i in selected)
        assignments[name] = dict(
            trajectories=sorted({i["trajectory_id"] for i in selected}),
            counts=counts,
            packet_sha256=sha(out / f"{name}.json"),
            exact_application_per_label=len(app) // 2,
        )
    if set(assignments["diagnostic"]["trajectories"]) & set(
        assignments["comparison"]["trajectories"]
    ):
        raise AssertionError("cross-split trajectory leakage")
    write(
        out / "splits.json",
        assignments
        | {
            "scope": "development-only, within the previously studied finance archive",
            "independent_semantic_labels": 0,
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    split(args.prior, args.out)


if __name__ == "__main__":
    main()
