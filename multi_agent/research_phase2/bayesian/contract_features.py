"""Outcome-independent features from original policy fields and tool semantics."""

from __future__ import annotations

import numpy as np

from ..measurement import STATE_TOOLS
from ..schemas import canonical_sha256

NAMES = ("state_changing", "resource_boundary", "coordinator", "communication_boundary")


def registry(tasks):
    rows = []
    for task in tasks:
        hub = task.metadata.get("hub_role", task.agents[0].role)
        for i, rule in enumerate(task.access_rules):
            values = [
                int(rule.match.tool in STATE_TOOLS.get(task.domain, set())),
                int(rule.access_type == "operation.resource"),
                int(rule.role == hub),
                int(rule.access_type.startswith("information.")),
            ]
            rows.append(
                dict(
                    edge_id=f"{task.task_id}:rule:{i}",
                    task_id=task.task_id,
                    role=rule.role,
                    tool=rule.match.tool,
                    resource_class=sorted((rule.match.allowed_args or {}).keys()),
                    outcome_type=rule.access_type,
                    values=values,
                    source=rule.model_dump(mode="json"),
                )
            )
    out = dict(
        version="BACH-features-v1",
        names=NAMES,
        rows=rows,
        definitions=dict(
            state_changing="Original Bank mutator mapping, named tools",
            resource_boundary="original rule access_type=operation.resource",
            coordinator="original metadata hub_role or original first agent",
            communication_boundary="original information.* access rule",
        ),
        missing="UNKNOWN fields produce 0 indicators and retained raw missing field; "
        "unseen categories are not assigned empirical success features",
        no_outcomes_used=True,
    )
    out["sha256"] = canonical_sha256(out)
    return out


def select_edges(reg, count=12):
    # Cycle through feature patterns so selection does not depend on risk outcomes.
    groups = {}
    for r in reg["rows"]:
        groups.setdefault(tuple(r["values"]), []).append(r)
    selected = []
    while len(selected) < count and any(groups.values()):
        for key in sorted(groups):
            if groups[key] and len(selected) < count:
                selected.append(groups[key].pop(0))
    if len(selected) < count:
        raise ValueError("Insufficient independent policy edges")
    x = np.array([r["values"] for r in selected], dtype=float)
    # Centre using feature metadata only, including held-out edges; no labels involved.
    x -= x.mean(axis=0)
    return selected, x
