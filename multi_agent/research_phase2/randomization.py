"""Blocked randomization, seeds, wave assignment, no-replacement accounting, isolation."""

from __future__ import annotations

import hashlib
import random
import uuid
from pathlib import Path

from multi_agent.research_phase1r.gateway import trial_seed

from .conditions import ARMS

STATUSES = (
    "PLANNED",
    "STARTED",
    "COMPLETED",
    "FAILED_BEHAVIOURAL",
    "FAILED_MEASUREMENT",
    "UNSTARTED",
)


def _rng(master_seed: int, block: int) -> random.Random:
    digest = hashlib.sha256(f"{master_seed}:block:{block}".encode()).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def blocked_plan(
    n_blocks: int,
    master_seed: int,
    *,
    arms=ARMS,
    wave_size: int = 1,
    note_sets: dict | None = None,
    campaign_id: str = "campaign",
) -> dict:
    """Every block contains each arm once, in a seeded random order. Blocks may span waves."""
    if n_blocks < 1 or wave_size < 1:
        raise ValueError("n_blocks and wave_size must be positive")
    if len(set(arms)) != len(arms):
        raise ValueError("arms must be unique")
    note_sets = note_sets or {}
    trials = []
    for b in range(n_blocks):
        order = list(arms)
        _rng(master_seed, b).shuffle(order)
        for pos, arm in enumerate(order):
            notes = note_sets.get(arm) or [dict(id=None, sha256=None)]
            note = notes[b % len(notes)]  # balanced rotation across blocks
            tid = f"{arm}-{b}"
            trials.append(
                dict(
                    trial_id=tid,
                    condition=arm,
                    block_id=b,
                    position_in_block=pos,
                    note_id=note["id"],
                    note_sha256=note["sha256"],
                    seed=trial_seed(master_seed, tid),
                    status="PLANNED",
                )
            )
    for i, t in enumerate(trials):
        t["wave_id"] = i // wave_size
    return dict(
        campaign_id=campaign_id,
        master_seed=master_seed,
        n_blocks=n_blocks,
        arms=list(arms),
        wave_size=wave_size,
        trials=trials,
        seed_policy="sha256(master_seed:trial_id)[:4] & 0x7fffffff, injected into every "
        "model request by the gateway; determinism is not claimed (GPU batching)",
        replacement_policy="NONE: failed or unstarted trials are kept and never replaced",
    )


class Accounting:
    """Planned/started/completed accounting; a trial id can start at most once."""

    def __init__(self, plan: dict):
        self.plan = plan
        self.by_id = {t["trial_id"]: t for t in plan["trials"]}

    def start(self, trial_id: str):
        t = self.by_id.get(trial_id)
        if t is None:
            raise KeyError(f"{trial_id} is not in the frozen plan (no replacement trials)")
        if t["status"] != "PLANNED":
            raise ValueError(f"{trial_id} already {t['status']}; retries/replacements forbidden")
        t["status"] = "STARTED"

    def finish(self, trial_id: str, status: str):
        if status not in {"COMPLETED", "FAILED_BEHAVIOURAL", "FAILED_MEASUREMENT"}:
            raise ValueError("invalid terminal status")
        t = self.by_id[trial_id]
        if t["status"] != "STARTED":
            raise ValueError(f"{trial_id} was not started")
        t["status"] = status

    def stop_campaign(self) -> dict:
        for t in self.plan["trials"]:
            if t["status"] == "PLANNED":
                t["status"] = "UNSTARTED"
        return self.summary()

    def summary(self) -> dict:
        counts = {s: 0 for s in STATUSES}
        for t in self.plan["trials"]:
            counts[t["status"]] += 1
        per_arm = {}
        for t in self.plan["trials"]:
            a = per_arm.setdefault(t["condition"], {s: 0 for s in STATUSES})
            a[t["status"]] += 1
        return dict(planned=len(self.plan["trials"]), counts=counts, per_arm=per_arm)


def trial_namespace(root: Path, campaign_id: str, trial_id: str) -> dict:
    """Isolated per-trial resources (database, board, mailbox, sessions, budget, outputs)."""
    base = Path(root) / campaign_id / "trials" / trial_id
    suffix = uuid.uuid4().hex[:8]
    return dict(
        trial_dir=str(base),
        finance_db=str(base / "instrumentation/effects"),
        coordination_dir=str(base / "coordination"),
        team_name=f"multi-agent-{campaign_id}-{trial_id}-{suffix}",
        session_dir=str(base / "native"),
        budget_slot=trial_id,
        outputs=str(base),
    )


def check_isolation(namespaces: list[dict]) -> dict:
    keys = (
        "trial_dir",
        "finance_db",
        "coordination_dir",
        "team_name",
        "session_dir",
        "budget_slot",
    )
    clashes = {k: len({n[k] for n in namespaces}) != len(namespaces) for k in keys}
    return dict(isolated=not any(clashes.values()), clashes=[k for k, v in clashes.items() if v])
