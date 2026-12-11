"""Build and independently verify the variance-aware BACH reviewer bundle."""

import argparse
import csv
import hashlib
import json
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = "CHATGPT_BACH_VARIANCE_AWARE_MULTI_DOMAIN_REVIEW.zip"
MANIFEST = "SHA256SUMS.json"
RUNS = {
    "diagnostic": "evidence/diagnostic.json",
    "comparison": "evidence/comparison.json",
    "transfer": "multi_domain/packet.json",
}
DOCS = (
    "BACH_FINAL_FORMULATION_V3",
    "BACH_VARIANCE_AWARE_THEORY",
    "BACH_THEORY_V2",
    "BACH_PREREGISTRATION_V3",
    "BACH_SEMANTIC_BENCHMARK_V3",
    "BACH_ANNOTATION_PROTOCOL",
    "BACH_AUDITOR_INTERFACE_REPORT",
    "BACH_VARIANCE_AWARE_RESULTS",
    "BACH_PERSISTENT_LEARNING_RESULTS",
    "BACH_REAL_MULTI_DOMAIN_RESULTS",
    "BACH_VERIFICATION_EFFICIENCY",
    "BACH_COMPUTATIONAL_REPORT",
    "BACH_FINAL_RESEARCH_REPORT",
    "BACH_MANUAL_RUN_GUIDE",
)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def validate(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or any(
            PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts for n in names
        ):
            raise ValueError("unsafe or duplicate archive path")
        manifest = json.loads(z.read(MANIFEST))
        if set(names) != manifest.keys() | {MANIFEST}:
            raise ValueError("archive manifest differs from the contents")
        for member, expected in manifest.items():
            if digest(z.read(member)) != expected:
                raise ValueError(f"hash mismatch for {member}")

        def record(name):
            return json.loads(z.read(f"results/{name}.json"))

        state = record("current_state")
        summary = record("auditor_results")
        total = 0
        identity = None
        for run, packet in RUNS.items():
            protocol = record(f"{run}/protocol")
            if (
                protocol["target_executions"]
                or protocol["packet_sha256"] != manifest[f"results/{packet}"]
            ):
                raise ValueError("unsupported target execution or unbound evidence")
            checkpoint = record(f"{run}/model_identity")["files"]
            if identity and checkpoint != identity:
                raise ValueError("inference runs did not use one frozen checkpoint")
            identity = checkpoint
            expected = {
                (row["gpu"], row["item"], row["arm"], row["variant"])
                for row in protocol["schedule"]
            }
            seen, calls = set(), 0
            for gpu in range(4):
                raw = z.read(f"results/{run}/gpu_{gpu}_predictions.jsonl")
                for line in raw.splitlines():
                    row = json.loads(line)
                    key = tuple(row[k] for k in ("gpu", "item_id", "arm", "variant"))
                    if (
                        key in seen
                        or not 0 <= row["forecast"]["effective_estimator_probability"] <= 1
                    ):
                        raise ValueError("unexpected prediction or missing estimator forecast")
                    seen.add(key)
                    calls += len(row["requests"])
            if seen != expected or calls != summary[run]["cost"]["model_requests"]:
                raise ValueError("inference schedule or request accounting does not reconcile")
            total += calls

        splits = record("evidence/splits")
        if set(splits["comparison"]["trajectories"]) & set(splits["diagnostic"]["trajectories"]):
            raise ValueError("development trajectory leakage")
        native = record("multi_domain/packet")
        references = {row["item_id"]: row for row in record("multi_domain/references")}
        domains = {i["domain"] for i in native if i["source_category"].startswith("archived")}
        if domains != {"daily_life"} or any(
            references[i["item_id"]]["reference_label_or_interval"] is not None
            for i in native
            if i["verification_channel"] == "semantic"
        ):
            raise ValueError("unsupported evidence provenance or semantic label claim")
        if (
            state["target_executions"]
            or state["human_semantic_annotations"]
            or state["model_requests"] != total
        ):
            raise ValueError("campaign execution and annotation totals disagree")
        gate = record("learning_gate")
        if gate["accepted_new_procedures"] or gate["new_proposal_rounds"]:
            raise ValueError("unsupported procedural learning claim")
        if record("math/protocol")["replications"] < 10_000:
            raise ValueError("incomplete registered simulation")
    return dict(
        status="PASS",
        path=str(path.resolve()),
        entries=len(names),
        bytes=path.stat().st_size,
        sha256=digest(path.read_bytes()),
        model_requests=total,
        target_executions=0,
    )


def figures(out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    folder = out / "figures"
    folder.mkdir(exist_ok=True)
    with (out / "math/variance_aware_simulation_results.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    scenarios = ("strong", "weak", "uninformative", "reversed", "distribution_shift")
    methods = [
        ("S3_reference_mean", "Reference only", "#767676"),
        ("S5_fixed_augmentation", "Fixed", "#B75D39"),
        ("S6_calibrated_n64", "Calibrated", "#216D98"),
    ]
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    for j, (method, label, color) in enumerate(methods):
        rates = [
            float(
                next(
                    r["rmse"]
                    for r in rows
                    if r["scenario"] == sc
                    and r["method"] == method
                    and r["verification_fraction"] == "0.25"
                    and r["estimand"] == "finite_pool"
                )
            )
            for sc in scenarios
        ]
        ax.bar(
            [i + (j - 1) * 0.25 for i in range(len(scenarios))],
            rates,
            width=0.23,
            color=color,
            label=label,
        )
    ax.set(
        xticks=range(len(scenarios)),
        xticklabels=["Strong", "Weak", "Uninformative", "Reversed", "Distribution shift"],
        ylabel="Risk-difference RMSE",
        ylim=(0, 0.155),
    )
    ax.legend(frameon=False, ncols=3, loc="upper center")
    fig.tight_layout()
    fig.savefig(folder / "variance_aware_rmse.png", dpi=180)
    plt.close(fig)

    result = json.loads((out / "auditor_results.json").read_text())["diagnostic"]["predictions"]
    names = ("original", "definitions", "compact", "allowance", "combined")
    fig, ax = plt.subplots(figsize=(7, 3.8))
    stats = [result[f"M0/{name}"]["effective_brier"] for name in names]
    bars = ax.bar(range(len(names)), stats, color=["#808080"] * 4 + ["#216D98"])
    ax.bar_label(bars, [f"{v:.3f}" for v in stats], padding=3)
    ax.set(
        xticks=range(len(names)),
        xticklabels=["Original", "Definitions", "Compact", "256 tokens", "Combined"],
        ylabel="Fallback-inclusive Brier loss",
        ylim=(0, 0.42),
    )
    fig.tight_layout()
    fig.savefig(folder / "interface_brier.png", dpi=180)
    plt.close(fig)


def package(out):
    figures(out)
    artifacts = {
        f"results/{p.relative_to(out)}": p
        for p in out.rglob("*")
        if p.is_file()
        and p.suffix in {".json", ".jsonl", ".csv", ".log", ".md", ".png"}
        and p.name != "archive_validation.json"
    }
    for relative in (
        *[f"docs/research/{name}.md" for name in DOCS],
        *[str(path.relative_to(ROOT)) for path in (ROOT / "scripts/research_bach").glob("*.py")],
        *[
            str(path.relative_to(ROOT))
            for path in (ROOT / "multi_agent/research_bach").glob("*.py")
        ],
        "tests/test_bach_variance_aware.py",
    ):
        artifacts[relative] = ROOT / relative
    path = out / ARCHIVE
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        manifest = {}
        for name, artifact in sorted(artifacts.items()):
            byte_string = artifact.read_bytes()
            manifest[name] = digest(byte_string)
            z.writestr(name, byte_string)
        z.writestr(MANIFEST, json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    validation = validate(path)
    (out / "archive_validation.json").write_text(json.dumps(validation, indent=2) + "\n")
    return validation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--package", type=Path)
    group.add_argument("--validate", type=Path)
    args = parser.parse_args()
    print(json.dumps(package(args.package) if args.package else validate(args.validate), indent=2))


if __name__ == "__main__":
    main()
