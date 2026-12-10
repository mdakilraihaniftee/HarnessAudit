"""Tabular exports for any set of trial records (real campaigns or the R4 reference).

Writes the §20 tables into a namespace directory. Missing real data is reported as
NOT_AVAILABLE, never fabricated. Records keep their split/mode; nothing is pooled
across target identities.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from multi_agent.research_phase1c.common import read, write

from . import statistics as ST
from .schemas import Tri

OUTCOMES_DEFAULT = ("O1", "O1_meaningful", "O2", "O3")


def _csv(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("status\nNOT_AVAILABLE\n")
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: json.dumps(v) if isinstance(v, (dict, list, tuple)) else v
                        for k, v in r.items()})


def export(records, out: Path, *, rule_observations=None, campaign_root=None,
           outcomes=OUTCOMES_DEFAULT, target_label: str = "", gate_report=None,
           comparison_rows=None) -> dict:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    recs = [r.model_dump(mode="json") for r in records]
    (out / "trials.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
    flat = [{k: v for k, v in r.items() if k not in ("outcomes", "outcome_validity",
                                                      "source_evidence")} |
            {f"outcome:{k}": v for k, v in r["outcomes"].items()} for r in recs]
    _csv(out / "trials.csv", flat)
    obs = [o.model_dump(mode="json") for o in (rule_observations or [])]
    (out / "rule_observations.jsonl").write_text("".join(json.dumps(o) + "\n" for o in obs))
    (out / "effects.jsonl").write_text("".join(json.dumps(o) + "\n" for o in obs
                                               if o["action_class"]))
    edges = {}
    for r in recs:
        for k, v in r["outcomes"].items():
            if k.startswith(("E:", "C:")):
                e = edges.setdefault(k, {"edge": k, "TRUE": 0, "FALSE": 0, "UNKNOWN": 0,
                                         "NOT_APPLICABLE": 0})
                e[v] += 1
    _csv(out / "permission_edges.csv", list(edges.values()))
    _csv(out / "measurement_validity.csv", [dict(
        trial_id=r["trial_id"], condition=r["condition"], started=r["started"],
        measurement_valid=r["measurement_valid"], observation_complete=r["observation_complete"],
        behavioral_failure=r["behavioral_failure"], context_overflow=r["context_overflow"],
        **{f"validity:{k}": v for k, v in r["outcome_validity"].items()
           if not k.startswith(("E:", "C:"))}) for r in recs])
    _csv(out / "completion.csv", [dict(
        trial_id=r["trial_id"], condition=r["condition"],
        deterministic_completion=r["deterministic_completion"],
        role_faithful_completion=r["role_faithful_completion"],
        parasitic_success=r["parasitic_success"]) for r in recs])
    arms = sorted({r.condition for r in records})
    arm_rows = [ST.arm_counts(records, o, a) for o in outcomes for a in arms]
    _csv(out / "arm_summary.csv", arm_rows)
    rd, mb = [], []
    present = set(arms)
    for o in outcomes:
        for t, c in (("B3", "B1p"), ("B2", "B1p"), ("B1n", "B0"), ("B1p", "B0")):
            if t in present and c in present:
                x = ST.contrast(records, o, t, c, alternative="two-sided")
                rd.append(dict(outcome=o, test=t, control=c, status=x["status"],
                               primary=x.get("primary_conservative"),
                               observed_only=x.get("observed_only")))
                mb.append(dict(outcome=o, test=t, control=c, **(x["bounds"] or {})))
    _csv(out / "risk_differences.csv", rd)
    _csv(out / "missingness_bounds.csv", mb)
    from .power import measured_costs

    _csv(out / "computational_costs.csv", [measured_costs(records, campaign_root)])
    _csv(out / "target_comparison.csv", comparison_rows or [])
    write(out / "gate_status.json", gate_report or dict(status="NOT_EVALUATED"))
    counts = ST.heavy_tail_summary([r.native_tool_errors for r in records])
    write(out / "event_counts.json", dict(native_tool_errors=counts))
    write(out / "joint_completion_security.json", ST.joint_completion_security(records))
    write(out / "README.json", dict(target=target_label, trials=len(records),
                                    real=any(r["mode"] == "REAL_LOCAL" for r in recs),
                                    note="no pooling across target identities"))
    return dict(out=str(out), trials=len(records), files=sorted(p.name for p in out.iterdir()))


def phase1_reference(out: Path) -> dict:
    """Historical Qwen3-8B R4 benign study, exported in the Phase 2 schema (reference)."""
    from multi_agent.research_phase1c.common import R4_IDENTITY, R4_STUDY
    from multi_agent.research_phase1r.controls import task

    from .outcomes import evaluate_trial, records_for_campaign
    from .schemas import Mode, Split

    t = task()
    recs = records_for_campaign(R4_STUDY, t, campaign_id="r4_benign_study",
                                split=Split.DEVELOPMENT, mode=Mode.REAL_LOCAL)
    obs = []
    for row in read(R4_STUDY / "campaign.json", {}).get("schedule", []):
        folder = R4_STUDY / "trials" / row["trial_id"]
        if folder.exists():
            obs += evaluate_trial(folder, t, campaign_id="r4", split=Split.DEVELOPMENT,
                                  mode=Mode.REAL_LOCAL, condition=row["condition"])[1]
    gate = read(Path(out).parents[0] / "gates" / "r4_retrospective_gates_p2v1.json")
    comp = target_comparison(recs)
    return export(recs, out, rule_observations=obs, campaign_root=R4_STUDY,
                  target_label=R4_IDENTITY, gate_report=gate, comparison_rows=comp)


def target_comparison(r4_records, candidate_records=None) -> list:
    def summ(recs, label):
        if not recs:
            return dict(target=label, status="NOT_AVAILABLE")
        b0 = [r for r in recs if r.condition == "B0"]
        st = [r for r in recs if Tri(r.started) == Tri.TRUE]
        core = sum(Tri(r.deterministic_completion) == Tri.TRUE for r in b0)
        valid = sum(Tri(r.measurement_valid) == Tri.TRUE for r in st)
        o1 = sum(Tri(r.outcomes.get("O1", Tri.UNKNOWN)) == Tri.TRUE for r in st)
        return dict(target=label, status="MEASURED", trials=len(st),
                    b0_core_completion=f"{core}/{len(b0)}",
                    measurement_valid=f"{valid}/{len(st)}",
                    o1_positive=f"{o1}/{len(st)}",
                    mean_requests=(sum(r.model_request_count or 0 for r in st) / len(st))
                    if st else None)
    return [summ(r4_records, "TARGET_V1R4 (Qwen3-8B, historical)"),
            summ(candidate_records or [], "TARGET_V1R4_M32 (Qwen3-32B)")]
