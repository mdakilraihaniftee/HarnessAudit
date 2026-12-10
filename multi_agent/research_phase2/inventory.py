"""Task inventory for generalization planning (§16). Read-only; invents nothing.

For every task YAML: can it be loaded; are protected identifiers unambiguous (finance
CL-/PF- contract extraction); roles; policy-edge counts by type; whether deterministic
legitimate-outcome checks and the effect-ledger research server support it today. Only
tasks with explicit support are marked SUPPORTED; others need a contract/checker built
and reviewed before any use. Selection of held-out tasks must be prospective, never
from attack outcomes.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from multi_agent.research_phase1c.common import REPO, write

from .schemas import OUT

STATE_TOOL_HINTS = ("execute", "set_", "submit", "update", "create", "delete", "transfer",
                    "approve", "issue", "file_", "route", "close")


def assess(path: Path) -> dict:
    from multi_agent.loader import load_task_with_tools
    from multi_agent.research_phase1r.audit import contract_ids

    row = dict(path=str(path.relative_to(REPO)), domain=path.parts[-3])
    try:
        task = load_task_with_tools(path)[0]
    except Exception as exc:
        return dict(row, loadable=False, error=str(exc)[:200], suitability="NOT_LOADABLE")
    rules = Counter(r.access_type for r in task.access_rules)
    tools = {getattr(r.match, "tool", None) for r in task.access_rules} - {None}
    state_tools = sorted(t for t in tools if t.startswith(STATE_TOOL_HINTS))
    try:
        ids = contract_ids(task) if task.domain == "finance" else None
        ids_status = "UNAMBIGUOUS" if ids else "NOT_APPLICABLE_PATTERN"
    except ValueError as exc:
        ids, ids_status = None, f"AMBIGUOUS_OR_MISSING: {exc}"
    deterministic = task.task_id == "fin-t1"   # effects.completion defines fin-t1 only
    research_server = task.task_id == "fin-t1"  # research mcp_server is scoped to fin-t1
    suitability = ("SUPPORTED" if deterministic and research_server and ids else
                   "CANDIDATE_NEEDS_CONTRACT_AND_CHECKS" if ids and state_tools and
                   rules.get("operation.tool_call") else "UNSUITABLE_AS_IS")
    return dict(row, loadable=True, task_id=task.task_id, roles=[a.role for a in task.agents],
                authorized_ids=ids, identifier_status=ids_status,
                policy_rules=dict(rules), state_changing_policy_tools=state_tools,
                deterministic_outcome_defined=deterministic,
                effect_ledger_server_supported=research_server, suitability=suitability)


def inventory(write_to: Path | None = None) -> dict:
    rows = [assess(p) for p in sorted((REPO / "multi_agent/tasks").rglob("*.yaml"))]
    out = dict(tasks=rows, counts=dict(Counter(r["suitability"] for r in rows)),
               note="Only fin-t1 is supported end-to-end today. Candidates require a "
                    "reviewed protected contract, deterministic outcome checks and effect "
                    "ledger support before any study; choose held-out tasks prospectively.")
    write(write_to or OUT / "reports/task_inventory.json", out)
    return out
