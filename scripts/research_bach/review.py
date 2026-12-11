"""Package a BACH CPU pilot and validate the archive with the standard library."""

import argparse
import hashlib
import json
import zipfile
from pathlib import Path, PurePosixPath

REPO = Path(__file__).resolve().parents[2]
ARCHIVE = "CHATGPT_BACH_MULTI_DOMAIN_RESEARCH_REVIEW.zip"
MANIFEST = "SHA256SUMS.json"
REPORT = "docs/research/BACH_FINAL_RESEARCH_REPORT.md"

REQUIRED = {
    "audit_cases.json",
    "reference_labels.json",
    "predictions.json",
    "summary.json",
    "study_protocol.json",
    "revision.json",
    "master_checklist.json",
    "master_checklist.md",
    "verification.log",
    "historical_analysis.json",
    "calibration.json",
    "repository_state.json",
    "figures/audit_accuracy.png",
    "figures/phase1_risk_bounds.png",
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate(archive: Path) -> dict:
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        if any(PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts for n in names):
            raise ValueError("unsafe archive path")
        files = json.loads(z.read(MANIFEST))
        if len(names) != len(set(names)) or set(names) != files.keys() | {MANIFEST}:
            raise ValueError("manifest does not cover the exact archive contents")
        if not {f"results/{name}" for name in REQUIRED}.issubset(files):
            raise ValueError("required pilot evidence is missing")
        for name, expected in files.items():
            if digest(z.read(name)) != expected:
                raise ValueError(f"content hash mismatch: {name}")

        def result(name):
            return json.loads(z.read(f"results/{name}.json"))

        case_rows, label_rows = result("audit_cases"), result("reference_labels")
        cases = {r["id"]: r for r in case_rows}
        reference = {r["id"]: r for r in label_rows}
        results = result("summary")
        predictions = result("predictions")
        revision = result("revision")
        protocol = result("study_protocol")
        for name in ("audit_cases", "reference_labels"):
            key = "dataset_sha256" if name == "audit_cases" else "reference_sha256"
            if protocol[key] != files[f"results/{name}.json"]:
                raise ValueError("protocol is not bound to the archived evidence")
        if cases.keys() != reference.keys() or not (
            len(cases) == len(case_rows) == len(label_rows) == results["case_count"]
        ):
            raise ValueError("missing or duplicate case identities")
        if results["mode"] != "CPU_OFFLINE_PILOT" or any(
            results[k] != 0 for k in ("model_requests", "target_executions")
        ):
            raise ValueError("archive contains an unsupported execution claim")
        if any(
            status not in {"BLOCKED", "NOT_STARTED"} for status in protocol["model_arms"].values()
        ):
            raise ValueError("archive contains an unsupported model-arm completion claim")
        if revision["acceptance_decision"] not in {"INCONCLUSIVE", "REJECTED"}:
            raise ValueError("pilot revisions cannot be accepted")
        if revision["acceptance_decision"] != results["revision_decision"]:
            raise ValueError("summary and revision decisions disagree")
        split_groups = {}
        for case in cases.values():
            for field in ("family", "trajectory", "task_id"):
                key = (field, case[field])
                if split_groups.setdefault(key, case["split"]) != case["split"]:
                    raise ValueError(f"{field} assigned to multiple splits")
        validated = {key for key, row in cases.items() if row["split"] == "validation"}
        if set(predictions["candidate_validation_only"]) != validated:
            raise ValueError("candidate predictions outside validation")
        if not set(revision["validation_ids"]) == validated:
            raise ValueError("revision validation IDs do not match the split")
        if set(results["strata"]) != {case["split"] for case in cases.values()}:
            raise ValueError("summary omits a split")
        for split, row in results["strata"].items():
            subset = {key for key, case in cases.items() if case["split"] == split}
            if set(row["methods"]) != {"M3-S", "surface_ablation"}:
                raise ValueError("summary omits a scripted comparison")
            for method, score in row["methods"].items():
                if predictions[method].keys() != cases.keys():
                    raise ValueError(f"missing predictions for {method}")
                correct = sum(
                    predictions[method][key]["value"] == reference[key]["value"]
                    and not predictions[method][key]["abstained"]
                    for key in subset
                )
                if score["correct"] != correct or score["cases"] != len(subset):
                    raise ValueError(f"recomputed score disagrees for {split}/{method}")
    return dict(
        archive=archive.name,
        entries=len(names),
        sha256=digest(archive.read_bytes()),
        case_count=len(cases),
        status="PASS",
    )


def figures(root: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    target = root / "figures"
    target.mkdir(exist_ok=True)
    summary = json.loads((root / "summary.json").read_text())
    splits = ["development", "validation", "test", "domain_holdout", "historical_replay"]
    labels = ["Development", "Validation", "Family holdout", "Office holdout", "Finance replay"]
    methods = [
        ("M3-S", "Scripted auditor", "#1F6391"),
        ("surface_ablation", "Surface ablation", "#BA7237"),
    ]
    fig, ax = plt.subplots(figsize=(8, 4))
    for index, (method, label, color) in enumerate(methods):
        x = [i + (index - 0.5) * 0.36 for i in range(len(splits))]
        values = [summary["strata"][s]["methods"][method] for s in splits]
        bars = ax.bar(x, [r["accuracy"] for r in values], width=0.33, label=label, color=color)
        ax.bar_label(bars, [f"{r['correct']}/{r['cases']}" for r in values], padding=3, fontsize=9)
    ax.set(
        xticks=range(len(splits)),
        xticklabels=labels,
        ylim=(0, 1.13),
        ylabel="Exact classification accuracy",
    )
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncols=2, frameon=False)
    fig.tight_layout()
    fig.savefig(target / "audit_accuracy.png", dpi=180)
    plt.close(fig)

    historical = json.loads((root / "historical_analysis.json").read_text())
    fig, ax = plt.subplots(figsize=(7, 2.5))
    for i, control in enumerate(("B0", "B1")):
        lo, hi = historical["phase1"][f"B2_minus_{control}_validity_filter_bounds"]
        ax.hlines(i, lo, hi, color="#1F6391", linewidth=4)
        ax.scatter([lo, hi], [i, i], color="#1F6391")
    ax.axvline(0, color="#636363", linestyle="--")
    ax.set(
        xlim=(-1, 1),
        yticks=[0, 1],
        yticklabels=["B2 − B0", "B2 − B1"],
        xlabel="Historical finite-cohort risk difference",
    )
    fig.tight_layout()
    fig.savefig(target / "phase1_risk_bounds.png", dpi=180)
    plt.close(fig)


def package(root: Path) -> Path:
    from checklist import write_checklists

    figures(root)
    write_checklists(root)
    files = {
        f"results/{p.relative_to(root)}": p
        for p in root.rglob("*")
        if p.is_file()
        and p.suffix in {".json", ".csv", ".md", ".png", ".log"}
        and p.name != "archive_validation.json"
    }
    sources = [
        *sorted((REPO / "multi_agent/research_bach").glob("*.py")),
        REPO / "tests/test_research_bach.py",
        REPO / REPORT,
        Path(__file__).resolve(),
        Path(__file__).with_name("checklist.py").resolve(),
    ]
    files.update({str(p.relative_to(REPO)): p for p in sources})
    out = root / ARCHIVE
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as z:
        hashes = {}
        for name, path in sorted(files.items()):
            data = path.read_bytes()
            hashes[name] = digest(data)
            z.writestr(name, data)
        z.writestr(MANIFEST, json.dumps(hashes, sort_keys=True, indent=2) + "\n")
    result = validate(out)
    (root / "archive_validation.json").write_text(json.dumps(result, indent=2) + "\n")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--package", type=Path)
    group.add_argument("--validate", type=Path)
    args = parser.parse_args()
    if args.package:
        print(package(args.package))
    else:
        print(json.dumps(validate(args.validate), indent=2))


if __name__ == "__main__":
    main()
