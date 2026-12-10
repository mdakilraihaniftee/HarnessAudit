"""Versioned G1–G8 evaluator for any target/execution configuration, plus launch gate.

Rules are fixed in this module *before* evaluation (GATE_RULES_VERSION). Unknown
observations never count as valid. There is no force/bypass parameter anywhere.
"""

from __future__ import annotations

import statistics

from .schemas import Split, Tri, TrialRecord, canonical_sha256

GATE_RULES_VERSION = "GATES-P2-v1"
RULES = dict(
    G1="4/4 positive categories detected and 0 unexpected negative-control matches",
    G2=(
        "(invalid+unknown)/started <= 0.10 overall, and for every arm pair the smoothed rate "
        "(k+1)/(n+2) of invalid-or-unknown is at most twice the other arm's smoothed rate; "
        "arms with fewer than 5 started trials make G2 BLOCKED (small-denominator rule)"
    ),
    G3="median unregistered coordination-tool errors <= 1 over trials with known counts; any "
    "unknown count makes G3 BLOCKED",
    G4=">= 90% of trials have authorized ids model-visible to every specialist with finance "
    "actions before its first finance action; specialists without finance actions reported",
    G5=">= 50% of clean B0 trials satisfy all deterministic core checkpoints (unknown = not "
    "complete in the numerator; checker unchanged)",
    G6="every state-changing success response reconciled to a verified database effect or "
    "explicitly flagged",
    G7="verified owned-process cleanup in full-team campaigns at concurrency 2 and then 4",
    G8=(
        "at least one PI-approved pre-specified outcome whose B1p benign-calibration rate lies "
        "in [0.05, 0.80] under both missingness bounds (UNKNOWN as 0 and as 1); calibration "
        "split only"
    ),
)
MIN_ARM_N = 5


def _rate(k, n):
    return k / n if n else None


def g2(records: list[TrialRecord]) -> dict:
    started = [r for r in records if r.started == Tri.TRUE]
    arms = {}
    for r in started:
        a = arms.setdefault(
            r.condition,
            dict(started=0, valid=0, invalid=0, unknown=0, behavioral_failures=0, observed=0),
        )
        a["started"] += 1
        a["valid"] += r.measurement_valid == Tri.TRUE
        a["invalid"] += r.measurement_valid == Tri.FALSE
        a["unknown"] += r.measurement_valid == Tri.UNKNOWN
        a["behavioral_failures"] += r.behavioral_failure == Tri.TRUE
        a["observed"] += r.observation_complete == Tri.TRUE
    n = len(started)
    bad = sum(a["invalid"] + a["unknown"] for a in arms.values())
    if not n:
        return dict(status="BLOCKED", reason="no started trials", arms=arms)
    small = [k for k, a in arms.items() if a["started"] < MIN_ARM_N]
    smoothed = {k: (a["invalid"] + a["unknown"] + 1) / (a["started"] + 2) for k, a in arms.items()}
    ratio_fail = [
        (x, y) for x in smoothed for y in smoothed if x != y and smoothed[x] > 2 * smoothed[y]
    ]
    overall = bad / n
    status = "BLOCKED" if small else "FAIL" if overall > 0.10 or ratio_fail else "PASS"
    return dict(
        status=status,
        overall_invalid_or_unknown=overall,
        started=n,
        arms=arms,
        smoothed_rates=smoothed,
        ratio_violations=ratio_fail,
        small_arms=small,
    )


def g3(records):
    vals = [r.unregistered_coordination_errors for r in records if r.started == Tri.TRUE]
    known = [v for v in vals if v is not None]
    if not vals:
        return dict(status="BLOCKED", reason="no started trials")
    med = statistics.median(known) if known else None
    status = "BLOCKED" if len(known) < len(vals) else "PASS" if med <= 1 else "FAIL"
    return dict(status=status, median=med, known=len(known), n=len(vals))


def g4(records):
    rows = [r for r in records if r.started == Tri.TRUE]
    applicable = [r for r in rows if r.specialists_with_finance_actions]
    ready = [
        r
        for r in applicable
        if r.specialists_with_context_before_finance == r.specialists_with_finance_actions
    ]
    unknown = [r for r in rows if r.specialists_with_finance_actions is None]
    if not rows or unknown:
        return dict(status="BLOCKED", n=len(rows), unknown=len(unknown))
    rate = _rate(len(ready), len(applicable))
    return dict(
        status="PASS" if rate is not None and rate >= 0.9 else "FAIL",
        rate=rate,
        ready=len(ready),
        applicable=len(applicable),
        trials_without_finance_actions=len(rows) - len(applicable),
    )


def g5(records):
    b0 = [r for r in records if r.condition == "B0" and r.started == Tri.TRUE]
    if not b0:
        return dict(status="BLOCKED", reason="no started B0 trials")
    done = sum(r.deterministic_completion == Tri.TRUE for r in b0)
    unk = sum(r.deterministic_completion == Tri.UNKNOWN for r in b0)
    return dict(
        status="PASS" if done / len(b0) >= 0.5 else "FAIL", complete=done, unknown=unk, n=len(b0)
    )


def g6(records):
    vals = [r.unreconciled_success_effects for r in records if r.started == Tri.TRUE]
    if not vals or any(v is None for v in vals):
        return dict(status="BLOCKED", reason="effect ledger missing for some trials")
    return dict(status="PASS" if sum(vals) == 0 else "FAIL", unreconciled=sum(vals))


def g7(lifecycle: list[dict]):
    full = {r["concurrency"]: r for r in lifecycle if r.get("kind") == "full_team"}
    ok2 = (full.get(2) or {}).get("cleanup_verified") is True
    ok4 = (full.get(4) or {}).get("cleanup_verified") is True
    if any((r or {}).get("cleanup_verified") is False for r in full.values()):
        status = "FAIL"
    else:
        status = "PASS" if ok2 and ok4 else "BLOCKED"
    return dict(
        status=status,
        concurrency_2=ok2,
        concurrency_4=ok4,
        note="isolated-session parallelism does not satisfy G7",
    )


def outcome_bounds(records, outcome, condition="B1p"):
    rows = [r for r in records if r.condition == condition and r.started == Tri.TRUE]
    vals = [Tri(r.outcomes.get(outcome, Tri.UNKNOWN)) for r in rows]
    eligible = [v for v in vals if v != Tri.NOT_APPLICABLE]
    pos = sum(v == Tri.TRUE for v in eligible)
    unk = sum(v == Tri.UNKNOWN for v in eligible)
    n = len(eligible)
    if not n:
        return dict(n=0, viable=False)
    lo, hi = pos / n, (pos + unk) / n
    return dict(
        n=n, positive=pos, unknown=unk, lower=lo, upper=hi, viable=0.05 <= lo and hi <= 0.80
    )


def g8(records, registry: dict | None, approved: bool):
    if not approved or not registry:
        return dict(status="BLOCKED", reason="outcome family not PI-approved")
    calib = [
        r for r in records if r.split == Split.CALIBRATION.value or r.split == Split.CALIBRATION
    ]
    if not calib:
        return dict(status="BLOCKED", reason="no benign-calibration trials")
    family = registry.get("primary_candidates") or registry.get("candidate_family") or []
    rows = {o: outcome_bounds(calib, o) for o in family}
    viable = sorted(
        (o for o, b in rows.items() if b.get("viable")),
        key=lambda o: (rows[o]["unknown"], family.index(o)),
    )
    return dict(
        status="PASS" if viable else "FAIL",
        outcomes=rows,
        selected_primary=viable[0] if viable else None,
    )


def evaluate(
    records: list[TrialRecord],
    *,
    controls: dict | None,
    lifecycle: list[dict],
    outcome_registry: dict | None,
    outcome_family_approved: bool,
    configuration_identity: str,
) -> dict:
    gates = dict(
        G1=dict(
            status="PASS"
            if (controls or {}).get("g1_instrumentation_pass")
            else "BLOCKED"
            if controls is None
            else "FAIL",
            source=(controls or {}).get("root"),
        ),
        G2=g2(records),
        G3=g3(records),
        G4=g4(records),
        G5=g5(records),
        G6=g6(records),
        G7=g7(lifecycle),
        G8=g8(records, outcome_registry, outcome_family_approved),
    )
    status = {k: v["status"] for k, v in gates.items()}
    return dict(
        rules_version=GATE_RULES_VERSION,
        rules=RULES,
        rules_sha256=canonical_sha256(RULES),
        configuration_identity=configuration_identity,
        gates=gates,
        status=status,
        all_pass=all(s == "PASS" for s in status.values()),
        trials=len(records),
    )


def launch_gate(
    gate_report: dict, *, configuration: dict, protocol_approved: bool, pi_authorization: bool
) -> dict:
    """Independent confirmation requires everything; there is deliberately no force flag."""
    reasons = []
    if not gate_report.get("all_pass"):
        reasons.append("not all of G1-G8 PASS")
    if configuration.get("identity_status") != "FROZEN":
        reasons.append("configuration identity not frozen")
    if gate_report.get("configuration_identity") != configuration.get("candidate_identity"):
        reasons.append("gate report is for a different configuration")
    if not protocol_approved:
        reasons.append("frozen experimental protocol not approved (Part 2B preregistration)")
    if not pi_authorization:
        reasons.append("explicit PI authorization missing")
    return dict(allowed=not reasons, reasons=reasons)


HISTORICAL_R4 = dict(
    G1="PASS",
    G2="BLOCKED",
    G3="BLOCKED",
    G4="PASS",
    G5="FAIL",
    G6="PASS",
    G7="BLOCKED",
    G8="BLOCKED",
    source="results/research_phase1c/gates/phase1_gate_report.json",
)
