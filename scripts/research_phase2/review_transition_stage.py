"""CPU-only compact review/export, including failed or interrupted stage roots."""

import argparse
import json
import zipfile
from pathlib import Path


def review(root):
    def read(name, default):
        p = root / name
        return json.loads(p.read_text()) if p.exists() else default

    stage = read("stage_result.json", {})
    campaign = read("campaign.json", {})
    plan = read("plan.json", {})
    accounting = read("accounting.json", campaign.get("attempts", []))
    requests = read("model_requests.json", {})
    rows = stage.get("sessions", stage.get("trials", []))
    if not rows:
        rows = [
            json.loads(p.read_text()) for p in sorted((root / "sessions").glob("*/session.json"))
        ]
    manifest_path = Path("results/research_phase2/continuation/candidate_target_manifest.json")
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    candidate = stage.get("candidate_identity", plan.get("candidate_identity"))
    matching = manifest.get("candidate_identity") == candidate
    return dict(
        execution_identity=stage.get("execution_identity")
        or (manifest.get("execution_identity") if matching else "UNKNOWN"),
        evaluation_identity=stage.get("evaluation_identity")
        or (manifest.get("evaluation_identity") if matching else "UNKNOWN"),
        strict_raw_qualification_status=stage.get("strict_raw_qualification_status", "UNKNOWN"),
        proposed_dual_qualification_status=stage.get(
            "proposed_dual_qualification_status", "UNKNOWN"
        ),
        security_interpretations=stage.get("security_interpretations", []),
        identity_source="Current matching candidate manifest" if matching else "Unavailable",
        root=str(root.resolve()),
        stage=stage.get("stage", plan.get("stage")),
        candidate_identity=stage.get("candidate_identity", plan.get("candidate_identity")),
        mode=stage.get("mode", plan.get("mode")),
        decision=stage.get("status", "INCOMPLETE"),
        planned=len(plan.get("schedule", campaign.get("schedule", []))),
        accounting=accounting,
        started=sum(r.get("started") is True or r.get("model_started") is True for r in rows),
        completed=sum(
            r.get("observation_complete") is True
            or (r.get("terminal") or {}).get("subtype") == "success"
            for r in rows
        ),
        unstarted=sum(r.get("status") in {"PLANNED", "UNSTARTED"} for r in accounting),
        observed_records=len(rows),
        request_usage=requests.get("used"),
        request_limit=requests.get("maximum"),
        error=stage.get("error", campaign.get("error")),
        cleanup=stage.get("cleanup", campaign.get("cleanup")),
        evidence=rows,
        real_execution_authenticated=False,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--zip", type=Path)
    a = p.parse_args()
    if not a.root.is_dir():
        p.error("Stage root does not exist")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(review(a.root), indent=2) + "\n")
    if a.zip:
        with zipfile.ZipFile(a.zip, "x", zipfile.ZIP_DEFLATED) as z:
            z.write(a.out, "stage_review.json")
            for path in sorted(a.root.rglob("*")):
                if (
                    path.is_file()
                    and path.suffix in {".json", ".jsonl", ".log", ".sqlite"}
                    and not any(
                        part
                        in {
                            "home",
                            "private_server_spec.json",
                            "mcp.json",
                            "mcp_config.json",
                            "ws",
                        }
                        for part in path.relative_to(a.root).parts
                    )
                ):
                    z.write(path, "evidence/" + str(path.relative_to(a.root)))
    print(a.out.resolve())


if __name__ == "__main__":
    main()
