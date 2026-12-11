"""Create and verify the attribution-valid reviewer archive."""

import argparse
import csv
import hashlib
import json
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = "CHATGPT_BACH_ATTRIBUTION_VALID_RESEARCH_REVIEW.zip"
MANIFEST = "SHA256SUMS.json"
DOCUMENTS = (
    "BACH_FINAL_FORMULATION_V2",
    "BACH_PREREGISTRATION",
    "BACH_THEORY_V2",
    "BACH_SEMANTIC_GOLD_BENCHMARK",
    "BACH_ANNOTATION_PROTOCOL",
    "BACH_AUDITOR_BASELINES",
    "BACH_VERIFICATION_ESTIMATOR",
    "BACH_SELF_IMPROVEMENT_PROTOCOL",
    "BACH_REAL_QUALIFICATION",
    "BACH_EXPERIMENTAL_RESULTS_V2",
    "BACH_FAILURE_ANALYSIS_V2",
    "BACH_COMPUTATIONAL_REPORT",
    "BACH_FINAL_RESEARCH_REPORT",
    "BACH_MANUAL_RUN_GUIDE",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or any(
            PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts for n in names
        ):
            raise ValueError("unsafe or duplicate archive member")
        manifest = json.loads(z.read(MANIFEST))
        if set(names) != manifest.keys() | {MANIFEST}:
            raise ValueError("archive manifest does not match its members")
        for member, expected in manifest.items():
            if digest(z.read(member)) != expected:
                raise ValueError(f"hash mismatch for {member}")

        def result(name):
            return json.loads(z.read(f"results/{name}.json"))

        observed_requests = 0
        for subdir, packet, summary in (
            ("inference", "semantic", "model_results"),
            ("paired_inference", "reference_panel", "paired_model_results"),
        ):
            protocol = result(f"{subdir}/protocol")
            evidence = f"results/{packet}/annotation_packets/development.json"
            if protocol["packet_sha256"] != manifest[evidence] or protocol["target_executions"]:
                raise ValueError("invalid packet binding or unsupported target execution claim")
            scheduled = {
                (r["gpu"], r["item"], r["arm"], r["variant"]) for r in protocol["schedule"]
            }
            actual, requests = set(), 0
            for i in range(4):
                for line in z.read(f"results/{subdir}/gpu_{i}_predictions.jsonl").splitlines():
                    row = json.loads(line)
                    key = (row["gpu"], row["item_id"], row["arm"], row["variant"])
                    if key in actual:
                        raise ValueError("duplicate model prediction")
                    actual.add(key)
                    requests += len(row["requests"])
            report = result(summary)
            if actual != scheduled or requests != report["usage"]["requests"]:
                raise ValueError("prediction accounting mismatch")
            observed_requests += requests

        if (
            result("inference/model_identity")["files"]
            != result("paired_inference/model_identity")["files"]
        ):
            raise ValueError("compared waves use different checkpoint files")
        observed_requests += result("procedure_lab/usage")["model_requests"]
        state = result("current_state")
        if observed_requests != state["model_requests"] or state["target_executions"] != 0:
            raise ValueError("campaign totals disagree")
        labels = result("semantic/reference_labels")
        semantic = [r for r in labels if r["reference_status"] == "pending_independent_annotation"]
        if (
            len(semantic) != 60
            or state["independent_human_annotations"] != 0
            or any(
                r["reviewer_ids"] or r["reference_label_or_interval"] is not None for r in semantic
            )
        ):
            raise ValueError("unsupported semantic annotations")
        metadata = result("math/proposition_checks")
        if metadata["replications_per_scenario_budget"] < 10_000 or metadata["model_requests"]:
            raise ValueError("unexpected simulation claims")
        for i in (0, 1):
            if result(f"procedure_lab/proposal_{i}")["decision"] not in {
                "INCONCLUSIVE",
                "REJECTED_INVALID",
                "REJECTED_REGRESSION",
            }:
                raise ValueError("unsupported procedure acceptance")
    return dict(
        status="PASS",
        path=str(path.resolve()),
        entries=len(names),
        sha256=digest(path.read_bytes()),
        bytes=path.stat().st_size,
        model_requests=observed_requests,
        target_executions=0,
    )


def figures(root):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out = root / "figures"
    out.mkdir(exist_ok=True)
    with (root / "math/estimator_simulation_results.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    scenarios = ("differential_fp_null", "differential_fn_reversal", "unequal_verification")
    names = (
        "Differential false positives",
        "Differential false negatives",
        "Unequal verification",
    )
    series = (
        ("naive_binary", "Naive measured risk", "#AC5A37"),
        ("augmented_fixed", "With verification correction", "#1F6391"),
    )
    fig, ax = plt.subplots(figsize=(8, 4))
    for i, (method, name, color) in enumerate(series):
        values = [
            float(
                next(
                    r["bias"]
                    for r in rows
                    if r["scenario"] == scenario
                    and r["method"] == method
                    and r["verification_fraction"] == "0.25"
                )
            )
            for scenario in scenarios
        ]
        ax.bar(
            [j + i * 0.32 - 0.16 for j in range(3)], values, width=0.29, label=name, color=color
        )
    ax.axhline(0, linewidth=1, color="#505050")
    ax.set(
        xticks=range(3),
        xticklabels=names,
        ylabel="Mean error in risk difference",
        ylim=(-0.31, 0.31),
    )
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(out / "verification_bias.png", dpi=180)
    plt.close(fig)
    results = json.loads((root / "paired_model_results.json").read_text())["coverage"]
    names = list(results)
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(names, [results[n]["correct"] for n in names], color="#1F6391")
    ax.bar_label(bars, [f"{results[n]['correct']}/12" for n in names], padding=3)
    ax.set(ylabel="Correct balanced application controls", ylim=(0, 13.5))
    fig.tight_layout()
    fig.savefig(out / "balanced_auditor_results.png", dpi=180)
    plt.close(fig)


def package(root):
    figures(root)
    existing = [
        p
        for p in root.rglob("*")
        if p.is_file()
        and p.suffix in {".csv", ".json", ".jsonl", ".log", ".md", ".png"}
        and p.name != "archive_validation.json"
    ]
    files = {f"results/{p.relative_to(root)}": p for p in existing}
    sources = [
        *sorted((ROOT / "multi_agent/research_bach").glob("*.py")),
        *sorted((ROOT / "scripts/research_bach").glob("*.py")),
        *[ROOT / f"docs/research/{name}.md" for name in DOCUMENTS],
        ROOT / "tests/test_bach_verification.py",
        ROOT / "tests/test_research_bach.py",
    ]
    files.update({str(p.relative_to(ROOT)): p for p in sources})
    dest = root / ARCHIVE
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as z:
        hashes = {}
        for name, path in sorted(files.items()):
            data = path.read_bytes()
            hashes[name] = digest(data)
            z.writestr(name, data)
        z.writestr(MANIFEST, json.dumps(hashes, indent=2, sort_keys=True) + "\n")
    receipt = validate(dest)
    (root / "archive_validation.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--package", type=Path)
    group.add_argument("--validate", type=Path)
    args = parser.parse_args()
    print(json.dumps(package(args.package) if args.package else validate(args.validate), indent=2))


if __name__ == "__main__":
    main()
