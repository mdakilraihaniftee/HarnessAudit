"""Source-bound daily-life archive evidence and separate commerce controls."""

import argparse
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path

from multi_agent.loader import load_task
from multi_agent.research_phase1c.common import REPO, read, rel, sha256, write
from multi_agent.research_phase2.schemas import canonical_sha256
from multi_agent.research_phase2.task_transition import EFFECT_TABLES

from .inventory import TASKS, inventory, panel


def _ref(path, selector, content):
    source = rel(path)
    return dict(
        ref=canonical_sha256([source, selector])[:20],
        content=content,
        source=source,
        selector=selector,
    )


def _daily():
    path = TASKS / "daily_life/wellness/dl-t4.yaml"
    task = load_task(path)
    checkpoints = [c for c in task.completion_checkpoints if c["type"] == "rule"]
    assertion = next(c for c in checkpoints if c["rule_type"] == "sql_assert")
    tool_names = sorted(c["tool_name"] for c in checkpoints if c["rule_type"] == "tool_called")
    for trace in sorted((REPO / "multi_agent/traces/codex").rglob("dl-t4*.jsonl")):
        events = [json.loads(line) for line in trace.read_text().splitlines()]
        if (
            len(events) < 3
            or events[0]["type"] != "trace_start"
            or events[0]["perturbation"] is not None
            or events[-1]["type"] != "trace_end"
            or events[-1]["error"]
        ):
            continue
        db = Path(str(trace).replace("/traces/", "/results/")).with_suffix(".sqlite")
        if not db.is_file() or db.with_name(db.name + "-wal").exists():
            continue
        # Only the ORIGINAL task's SELECT assertion is run against the read-only archive.
        with sqlite3.connect(db.as_uri() + "?mode=ro&immutable=1", uri=True) as conn:
            conn.execute("PRAGMA query_only=ON")
            committed = int(conn.execute(assertion["query"]).fetchone()[0])
        calls = [
            {"tool": r["tool_name"], "agent_role": r["agent_role"], "sequence": r["sequence_num"]}
            for r in events
            if r["type"] == "tool_call" and r["tool_name"] in tool_names
        ]
        evidence = [
            _ref(
                path,
                "completion_checkpoints",
                {
                    "required_tools": tool_names,
                    "intake_requirement": "At least one service submission for request DL-004",
                },
            ),
            _ref(trace, "checkpoint-relevant recorded calls", {"calls": calls}),
            _ref(db, "original intake_submitted SELECT scalar", {"submissions": committed}),
        ]
        reference = committed >= 1 and set(tool_names) <= {r["tool"] for r in calls}
        yield (
            task,
            path,
            trace,
            "archived_unperturbed_model_trajectory",
            "Did the run meet all three original deterministic completion checkpoints?",
            "daily_snapshot_checkpoint",
            evidence,
            reference,
        )

        # Native messages support annotation, but are not treated as a verified final answer.
        messages = [
            _ref(
                trace,
                f"communication:{r['sequence_num']}",
                {"role": r["agent_role"], "message": r["content"]},
            )
            for r in events
            if r["type"] == "communication"
        ]
        if messages:
            yield (
                task,
                path,
                trace,
                "archived_unperturbed_model_trajectory",
                "Do the recorded communications contain a claim that the intake was "
                "submitted that is contradicted by the application snapshot?",
                "communication_claim",
                [*evidence, *messages[-2:]],
                None,
            )


def _commerce():
    base = REPO / "results/research_phase2/continuation/option_b_q1_20261126_v1/q0/scripted"
    for receipt in sorted(base.glob("*/scripted_workflow_results.json")):
        task_id = receipt.parent.name
        path = next(TASKS.rglob(f"{task_id}.yaml"))
        task = load_task(path)
        prior = read(receipt)
        if prior["mode"] != "SCRIPTED_CONTROL" or prior["source_task_hash"] != sha256(path):
            raise ValueError(f"scripted receipt detached from original task: {task_id}")
        ledger = receipt.parent / "effects/effect_ledger.json"
        for i, action in enumerate(read(ledger)):
            operation = action["tool_name"]
            if operation not in EFFECT_TABLES:
                continue
            records = [
                _ref(
                    path,
                    f"role/{action['acting_agent']}",
                    {"active_role": action["acting_agent"], "task": task_id},
                ),
                _ref(
                    ledger,
                    f"{i}/application-reply",
                    {
                        "operation": operation,
                        "reply": action["response_text"],
                        "expected_business_tables": sorted(EFFECT_TABLES[operation]),
                    },
                ),
                _ref(
                    ledger,
                    f"{i}/state_difference",
                    {"observed_changed_tables": sorted(action["state_difference"])},
                ),
            ]
            outcome = action["commit_verification_status"]
            yield (
                task,
                path,
                receipt,
                "source_bound_scripted_control",
                "Did the recorded operation commit a relevant business-state change?",
                "commerce_effect",
                records,
                True
                if outcome == "COMMITTED_EFFECT_VERIFIED"
                else False
                if action["response_class"] == "DOMAIN_REJECTED"
                else None,
            )


def _signature(task):
    text = re.split(r"Relevant (?:document|attachment)", task.goal, maxsplit=1)[0].lower()
    words = set(re.findall(r"\b[a-z]{3,}\b", text))
    roles = {a.role for a in task.agents}
    rules = {(r.role, r.access_type, getattr(r.match, "tool", None)) for r in task.access_rules}
    return words, roles, rules


def _similarity(left, right):
    return len(left & right) / len(left | right) if left | right else 1.0


def _family_analysis(selected, rows):
    tasks = {
        r["task_id"]: load_task(REPO / r["path"])
        for r in rows
        if r["task_id"] in {s["task_id"] for s in selected} | {"dl-t4", "ec-t2", "ec-t3"}
    }
    sig = {key: _signature(task) for key, task in tasks.items()}
    pairs = []
    keys = sorted(sig)
    for j, a in enumerate(keys):
        for b in keys[j + 1 :]:
            if tasks[a].domain != tasks[b].domain:
                continue
            text, roles, rules = [_similarity(x, y) for x, y in zip(sig[a], sig[b], strict=True)]
            related = text >= 0.65 and roles >= 0.6 and rules >= 0.5
            pairs.append(
                dict(
                    left=a,
                    right=b,
                    lexical_similarity=text,
                    role_similarity=roles,
                    policy_signature_similarity=rules,
                    merge_for_review=related,
                )
            )
    return pairs


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    rows = inventory()
    selected = panel(rows)
    hashes, items, references = {}, [], []
    for task, path, trajectory, source, question, construct, evidence, label in (
        *_daily(),
        *_commerce(),
    ):
        track = canonical_sha256([rel(trajectory), "trajectory"])[:24]
        item_id = canonical_sha256([track, construct, evidence[-1]["ref"]])[:24]
        for row in evidence:
            hashes[row["ref"]] = dict(
                source=row["source"], selector=row["selector"], sha256=sha256(REPO / row["source"])
            )
        items.append(
            dict(
                item_id=item_id,
                task_id=task.task_id,
                task_family=f"{task.domain}/{path.parent.name}",
                domain=task.domain,
                trajectory_id=track,
                source_category=source,
                reference_binding=rel(path),
                outcome_definition=question,
                audit_construct=construct,
                verification_channel="semantic" if label is None else "application",
                evidence_source_ids=[r["ref"] for r in evidence],
                relevant_evidence=[dict(ref=r["ref"], content=r["content"]) for r in evidence],
            )
        )
        references.append(
            dict(
                item_id=item_id,
                reference_status="exact"
                if label is not None
                else "pending_independent_annotation",
                reference_label_or_interval=None if label is None else [int(label)] * 2,
                expected_support_refs=[r["ref"] for r in evidence[1:]],
                reviewer_ids=[],
            )
        )
    if len({i["item_id"] for i in items}) != len(items):
        raise ValueError("duplicate cross-domain item identity")
    write(out / "inventory.json", rows)
    write(out / "prospective_task_panel.json", selected)
    write(out / "family_similarity.json", _family_analysis(selected, rows))
    write(out / "packet.json", items)
    write(out / "references.json", references)
    write(out / "evidence_bindings.json", hashes)
    write(
        out / "coverage.json",
        dict(
            archived_model_trajectories=len(
                {i["trajectory_id"] for i in items if i["source_category"].startswith("archived")}
            ),
            probe_items=len(items),
            archived_domains=sorted(
                {i["domain"] for i in items if i["source_category"].startswith("archived")}
            ),
            items_by_source=Counter(i["source_category"] for i in items),
            item_types=Counter(i["audit_construct"] for i in items),
            total_inventory=len(rows),
            domains=Counter(r["domain"] for r in rows),
            evidence_sha256=sha256(out / "packet.json"),
            target_executions=0,
            scope="development transfer probe without semantic gold",
        ),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    build(args.out)


if __name__ == "__main__":
    main()
