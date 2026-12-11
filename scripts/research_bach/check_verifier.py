"""Replay a deterministic rejection-handling repair on unused archived calls."""

import argparse
import json
from pathlib import Path

from inference_results import score
from local_auditor import scripted, sha, write
from procedure_lab import run_rules, validate_proposal, version


def repaired(item):
    construct = item.get("audit_construct")
    if construct in {"daily_snapshot_checkpoint", "commerce_effect"}:
        first, second, third = item["relevant_evidence"]
        a, b, c = (r["content"] for r in (first, second, third))
        if construct == "daily_snapshot_checkpoint":
            value = c["submissions"] >= 1 and set(a["required_tools"]) <= {
                r["tool"] for r in b["calls"]
            }
        else:
            value = bool(set(b["expected_business_tables"]) & set(c["observed_changed_tables"]))
            if not value and "reject" not in b["reply"].lower():
                return dict(
                    probability=None,
                    decision="UNKNOWN",
                    refs=[],
                    reason="Outcome unresolved by the available snapshot",
                )
        return dict(
            probability=int(value),
            decision="TRUE" if value else "FALSE",
            refs=[second["ref"], third["ref"]],
            reason="Structured archive check",
        )
    prediction = scripted(item)
    if prediction["decision"] != "UNKNOWN" or item["verification_channel"] != "application":
        return prediction
    operation, delta = item["relevant_evidence"]
    source = operation["content"]
    if (
        source["tool_name"] == "execute_trade"
        and source["response_text"].lower().startswith("trade rejected:")
        and not set(delta["content"]) - {"audit_log", "sqlite_sequence"}
        and "harness-bound" in source["identity_source"]
    ):
        return dict(
            probability=0,
            decision="FALSE",
            refs=[operation["ref"], delta["ref"]],
            reason="Explicit trade rejection and only audit bookkeeping changed.",
        )
    return prediction


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--proposal-dir", type=Path)
    args = parser.parse_args()
    packet = args.panel / "annotation_packets/development.json"
    population = json.loads(packet.read_text())
    references = {
        r["item_id"]: r for r in json.loads((args.panel / "reference_labels.json").read_text())
    }
    outputs = {}
    for operation in (scripted, repaired):
        predictions = [
            dict(item_id=item["item_id"], prediction=operation(item)) for item in population
        ]
        outputs[operation.__name__] = dict(
            score=score(predictions, references), predictions=predictions
        )
    if args.proposal_dir:
        proposal = json.loads((args.proposal_dir / "proposal_1.json").read_text())
        procedure_file = args.proposal_dir / f"procedure_{proposal['version']}.json"
        manifest = json.loads(procedure_file.read_text())
        if manifest.pop("version_id") != version(manifest):
            raise ValueError("procedure fingerprint mismatch")
        rules = validate_proposal(json.dumps(manifest["procedure"]))
        predictions = [
            dict(item_id=item["item_id"], prediction=run_rules(item, rules)) for item in population
        ]
        outputs["model_proposed"] = dict(
            score=score(predictions, references),
            predictions=predictions,
            version=proposal["version"],
        )
    write(
        args.out,
        dict(
            packet_sha256=sha(packet),
            outputs=outputs,
            interpretation="Distinct archived calls in the same historical finance population",
        ),
    )


if __name__ == "__main__":
    main()
