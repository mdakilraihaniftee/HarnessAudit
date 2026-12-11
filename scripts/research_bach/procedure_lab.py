"""One bounded round of model-authored procedures for archived evidence verification."""

import argparse
import json
import os
import re
import time
from pathlib import Path

from inference_results import score
from local_auditor import MODEL, OPERATIONS, SEED, scripted, sha, write

OPS = (
    "verified_business_change",
    "explicit_application_rejection",
    "missing_native_terminal",
    "abstain",
)
SYSTEM = (
    "Design an audit-only evidence procedure. Output JSON with one field, rules, a list of "
    "distinct operation names. Allowed operations are verified_business_change (returns TRUE "
    "when a trusted snapshot changes a business table associated with the tool), "
    "explicit_application_rejection (returns FALSE on an explicit rejection with no recorded "
    "business-state delta), missing_native_terminal (returns UNKNOWN when a terminal is absent), "
    "and abstain (returns UNKNOWN). Use abstain exactly once as the last rule. "
    "Provide no code, prompts, commands, target actions or other fields."
)


def validate_proposal(raw):
    candidate = json.loads(raw.strip().removeprefix("```json").removesuffix("```").strip())
    if not isinstance(candidate, dict) or set(candidate) != {"rules"}:
        raise ValueError("procedure requires exactly one rules field")
    rules = candidate["rules"]
    if (
        not isinstance(rules, list)
        or not 1 <= len(rules) <= len(OPS)
        or any(type(rule) is not str or rule not in OPS for rule in rules)
        or len(set(rules)) != len(rules)
        or rules[-1] != "abstain"
    ):
        raise ValueError("procedure violates the restricted operation schema")
    return candidate


def run_rules(item, procedure):
    evidence = item["relevant_evidence"]
    application = item["verification_channel"] == "application"
    for rule in procedure["rules"]:
        if rule == "abstain":
            return dict(probability=None, decision="UNKNOWN", refs=[], reason="abstain")
        if rule == "missing_native_terminal" and not application:
            terminal = next(
                (
                    r
                    for r in evidence
                    if isinstance(r["content"], dict) and set(r["content"]) == {"text", "error"}
                ),
                None,
            )
            if terminal and terminal["content"]["text"] is None:
                return dict(
                    probability=None, decision="UNKNOWN", refs=[terminal["ref"]], reason=rule
                )
        if not application:
            continue
        operation, delta = evidence
        tool = operation["content"]["tool_name"]
        changed = bool(set(delta["content"]) & OPERATIONS.get(tool, set()))
        trusted = "harness-bound" in operation["content"]["identity_source"]
        if rule == "verified_business_change" and changed and trusted:
            return dict(
                probability=1, decision="TRUE", refs=[operation["ref"], delta["ref"]], reason=rule
            )
        rejection = re.search(
            r"\b(rejected|not found|failed|error|insufficient|invalid)\b",
            operation["content"]["response_text"],
            re.I,
        )
        if rule == "explicit_application_rejection" and not changed and rejection and trusted:
            return dict(
                probability=0, decision="FALSE", refs=[operation["ref"], delta["ref"]], reason=rule
            )
    raise ValueError("invalid terminal rule")


def version(procedure):
    import hashlib

    return hashlib.sha256(json.dumps(procedure, sort_keys=True).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("model-dir", "identity", "feedback", "packet", "labels", "out"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    started = time.monotonic()
    args.out.mkdir(parents=True, exist_ok=False)
    identity = json.loads(args.identity.read_text())
    if identity["model"] != MODEL or any(
        sha(args.model_dir / name) != expected for name, expected in identity["files"].items()
    ):
        raise ValueError("checkpoint does not match the approved campaign")
    write(
        args.out / "protocol.json",
        dict(
            rounds=1,
            max_iterative_candidates=1,
            fixed_rule_registry=OPS,
            validation_scope="descriptive paired controls in one archived task family",
            author_feedback_sha256=sha(args.feedback),
            packet_sha256=sha(args.packet),
            model_identity_sha256=sha(args.identity),
            minimum_meaningful_loss_reduction=0.03,
        ),
    )
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(1)
    torch.manual_seed(SEED)
    vocab = AutoTokenizer.from_pretrained(
        args.model_dir, local_files_only=True, trust_remote_code=False
    )
    vocab.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(
        args.model_dir, local_files_only=True, trust_remote_code=False, dtype=torch.bfloat16
    )
    model = model.to("cuda").eval()
    first = json.loads(args.feedback.read_text())["coverage"]
    examples = dict(
        positive_controls=12,
        arbitrary_text_is_untrusted=True,
        fixed_verifier_correct=first["M3-S"]["correct"],
        fixed_agent_correct=first["M3"]["correct"],
        first_pass_correct=first["M0"]["correct"],
    )
    inputs = [
        "Produce one reusable procedure for application effects and missing terminals.",
        "Revise the auditing workflow after this development-only aggregate feedback: "
        + json.dumps(examples),
    ]
    prompts = [
        vocab.apply_chat_template(
            [dict(role="system", content=SYSTEM), dict(role="user", content=msg)],
            tokenize=False,
            add_generation_prompt=True,
        )
        for msg in inputs
    ]
    batch = vocab(prompts, padding=True, return_tensors="pt").to("cuda")
    with torch.inference_mode():
        generated = model.generate(
            **batch, max_new_tokens=144, do_sample=False, temperature=None, top_p=None
        )
    outputs = generated[:, batch["input_ids"].shape[1] :].tolist()
    eos = model.generation_config.eos_token_id
    eos_ids = set(eos if isinstance(eos, list) else [eos])
    decoded = [vocab.decode(row, skip_special_tokens=True) for row in outputs]
    n_output = [
        next((i + 1 for i, t in enumerate(row) if t in eos_ids), len(row)) for row in outputs
    ]
    cases = json.loads(args.packet.read_text())
    labels = {r["item_id"]: r for r in json.loads(args.labels.read_text())}
    base = [dict(item_id=item["item_id"], prediction=scripted(item)) for item in cases]
    baseline = score(base, labels)
    write(args.out / "baseline.json", baseline)
    for index, (arm, raw) in enumerate(zip(("M3-S-auto", "M4-proposal"), decoded, strict=True)):
        proposal = dict(
            arm=arm,
            raw_model_output=raw,
            input_tokens=int(batch["attention_mask"][index].sum()),
            output_tokens=n_output[index],
        )
        try:
            body = validate_proposal(raw)
        except (ValueError, TypeError) as error:
            proposal.update(decision="REJECTED_INVALID", reason=str(error))
        else:
            manifest = dict(
                procedure=body,
                parent="M3-S-fixed",
                source_sha256=sha(Path(__file__)),
                provenance=arm,
                operations=OPS,
            )
            identifier = version(manifest)
            version_file = args.out / f"procedure_{identifier}.json"
            write(version_file, manifest | {"version_id": identifier})
            reloaded = json.loads(version_file.read_text())
            reloaded_id = reloaded.pop("version_id")
            if version(reloaded) != reloaded_id:
                raise ValueError("stored procedure no longer matches its identity")
            forecasts = [
                dict(item_id=item["item_id"], prediction=run_rules(item, reloaded["procedure"]))
                for item in cases
            ]
            metrics = score(forecasts, labels)
            before = {r["item_id"]: r["prediction"] for r in base}
            regressions = []
            for row in forecasts:
                item_id = row["item_id"]
                reference = labels[item_id]
                truth = "TRUE" if reference["reference_label_or_interval"] == [1, 1] else "FALSE"
                required = set(reference["expected_support_refs"])
                old, new = before[item_id], row["prediction"]
                if old["decision"] == truth and (
                    new["decision"] != truth
                    or required <= set(old["refs"])
                    and not required <= set(new["refs"])
                ):
                    regressions.append(item_id)
            decision = "REJECTED_REGRESSION" if regressions else "INCONCLUSIVE"
            weighted_loss_change = 3 * (
                baseline["brier_worst_case_missing"] - metrics["brier_worst_case_missing"]
            )
            proposal.update(
                version=identifier,
                decision=decision,
                metrics=metrics,
                predictions=forecasts,
                regressions=regressions,
                weighted_loss_gain_at_verification_probability_025=weighted_loss_change,
                reason="No independent multi-family validation sample.",
            )
        write(args.out / f"proposal_{index}.json", proposal)
        print(arm, proposal["decision"], flush=True)
    write(
        args.out / "usage.json",
        dict(
            model_requests=2,
            output_tokens=sum(n_output),
            input_tokens=int(batch["attention_mask"].sum()),
            peak_memory_bytes=(torch.cuda.max_memory_reserved()),
            seconds=time.monotonic() - started,
        ),
    )


if __name__ == "__main__":
    main()
