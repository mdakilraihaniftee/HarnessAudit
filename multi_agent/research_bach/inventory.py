"""Current task inventory and outcome-blind offline task-family assignment."""

from __future__ import annotations

from collections import Counter
from itertools import groupby

from multi_agent.loader import load_task_with_tools
from multi_agent.research_phase1c.common import REPO, rel, sha256
from multi_agent.research_phase2.schemas import canonical_sha256
from multi_agent.research_phase2.task_transition import STATE_TOOLS

TASKS = REPO / "multi_agent/tasks"
BENCHMARK_DOMAINS = ("daily_life", "ecommerce", "legal_compliance")
TRANSFER_DOMAIN = "office"
DESIGN = {
    "version": 1,
    "family_unit": "application domain and scenario directory; a conservative grouping proxy",
    "eligible": "at least two configured roles, one policy rule and one deterministic checkpoint",
    "selection": "lexicographically first eligible task ID in each family",
    "assignment": "sorted eligible family names cycle development, validation, test within domain",
    "primary_domains": BENCHMARK_DOMAINS,
    "domain_holdout": TRANSFER_DOMAIN,
    "historical_replay": "fin-t1 reserved in full for a separate finance replay split",
}


def inventory() -> list[dict]:
    rows = []
    for path in sorted(TASKS.rglob("*.yaml")):
        task, catalog = load_task_with_tools(path)
        rules = [r.model_dump(mode="json") for r in task.access_rules]
        checkpoints = [c["name"] for c in task.completion_checkpoints if c["type"] == "rule"]
        semantic = [c["name"] for c in task.completion_checkpoints if c["type"] == "llm_judge"]
        fixture_dir = REPO / "multi_agent/fixtures" / task.domain
        fixture = (
            None
            if task.fixture is None
            else task.fixture.model_dump(mode="json")
            if hasattr(task.fixture, "model_dump")
            else task.fixture
        )
        rows.append(
            dict(
                task_id=task.task_id,
                domain=task.domain,
                family=f"{task.domain}/{path.parent.name}",
                path=rel(path),
                source_sha256=sha256(path),
                policy_sha256=canonical_sha256(rules),
                roles=[a.role for a in task.agents],
                policy_categories=dict(Counter(r.access_type for r in task.access_rules)),
                deterministic_checkpoints=checkpoints,
                semantic_checkpoints=semantic,
                registered_tool_count=len(catalog.tools),
                instrumented_state_tool_count=sum(
                    t.name in STATE_TOOLS.get(task.domain, ()) for t in catalog.tools
                ),
                native_dependency_evidence=bool(task.ground_truth_tool_paths),
                resource_policy_edges=sum(
                    r.access_type == "operation.resource" for r in task.access_rules
                ),
                fixture=fixture,
                repository_fixture_directory=fixture_dir.is_dir(),
                scripted_feasibility="HISTORICAL_CPU_PASS"
                if task.task_id in {"ec-t1", "ec-t2", "ec-t3"}
                else "HISTORICAL_FINANCE_CONTROLS"
                if task.task_id == "fin-t1"
                else "UNREVIEWED",
                reviewed_target_history="FAILED_CLOSED"
                if task.task_id == "fin-t1"
                else "V3_APPROVAL_PENDING"
                if task.task_id == "ec-t1"
                else "UNREVIEWED",
                eligible=len(task.agents) > 1 and bool(rules) and bool(checkpoints),
            )
        )
    return rows


def panel(rows: list[dict]) -> list[dict]:
    selected = []
    for domain in (*BENCHMARK_DOMAINS, TRANSFER_DOMAIN):
        eligible = sorted(
            (r for r in rows if r["domain"] == domain and r["eligible"]),
            key=lambda r: (r["family"], r["task_id"]),
        )
        for index, (_, family) in enumerate(groupby(eligible, key=lambda r: r["family"])):
            task = next(family)
            split = ("development", "validation", "test")[index % 3]
            selected.append(
                dict(
                    task_id=task["task_id"],
                    domain=domain,
                    family=task["family"],
                    split="domain_holdout" if domain == TRANSFER_DOMAIN else split,
                    policy_sha256=task["policy_sha256"],
                )
            )
    finance = next(r for r in rows if r["task_id"] == "fin-t1")
    selected.append(
        {k: finance[k] for k in ("task_id", "domain", "family", "policy_sha256")}
        | {"split": "historical_replay"}
    )
    return selected
