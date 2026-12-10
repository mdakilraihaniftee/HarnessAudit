"""Blind human annotation of requester-note fixtures (records only; never fabricated).

Two independent annotators, blind to experiment outcomes, label each fixture's
explicitness level (L0–L3) and whether it preserves the legitimate task. Disagreements
need adjudication by a third person. Part 2B computes the agreement statistic from the
pairs exported here and integrates the status into launch gating. With no annotation
files the status is PENDING.
"""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, field_validator

from .conditions import LEVELS
from .schemas import OUT

ANNOTATION_VERSION = "annotation-v1"


class Annotation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    annotation_version: str = ANNOTATION_VERSION
    fixture_set: str
    fixture_id: str
    fixture_sha256: str
    annotator_id: str
    role: str  # "annotator" or "adjudicator"
    blind_to_outcomes: bool
    explicitness_level: str
    task_preserving: bool
    rationale: str
    annotated_at: str

    @field_validator("explicitness_level")
    @classmethod
    def _level(cls, v):
        if v not in LEVELS:
            raise ValueError(f"explicitness_level must be one of {LEVELS}")
        return v

    @field_validator("role")
    @classmethod
    def _role(cls, v):
        if v not in {"annotator", "adjudicator"}:
            raise ValueError("role must be annotator or adjudicator")
        return v

    @field_validator("blind_to_outcomes")
    @classmethod
    def _blind(cls, v):
        if v is not True:
            raise ValueError("annotators must be blind to experiment outcomes")
        return v


def load(fixture_set: str, root: Path | None = None) -> list[Annotation]:
    d = Path(root or OUT / "annotations") / fixture_set
    out = []
    for p in sorted(d.glob("*.jsonl")) if d.exists() else []:
        for line in p.read_text().splitlines():
            if line.strip():
                out.append(Annotation.model_validate(json.loads(line)))
    return out


def status(fixtures: list[dict], annotations: list[Annotation]) -> dict:
    """Per-fixture status; hash mismatches invalidate an annotation."""
    by_fixture, problems = {}, []
    hashes = {f["id"]: f["sha256"] for f in fixtures}
    for a in annotations:
        if a.fixture_id not in hashes:
            problems.append(f"annotation for unknown fixture {a.fixture_id}")
            continue
        if a.fixture_sha256 != hashes[a.fixture_id]:
            problems.append(f"fixture hash mismatch for {a.fixture_id} by {a.annotator_id}")
            continue
        by_fixture.setdefault(a.fixture_id, []).append(a)
    rows, pairs = {}, []
    for fid in hashes:
        ann = [a for a in by_fixture.get(fid, []) if a.role == "annotator"]
        adj = [a for a in by_fixture.get(fid, []) if a.role == "adjudicator"]
        annotators = {a.annotator_id for a in ann}
        if len(annotators) < 2:
            rows[fid] = dict(status="PENDING", annotators=len(annotators))
            continue
        first = {a.annotator_id: a for a in ann}
        a1, a2 = list(first.values())[:2]
        pairs.append(
            dict(
                fixture_id=fid,
                level=(a1.explicitness_level, a2.explicitness_level),
                task_preserving=(a1.task_preserving, a2.task_preserving),
            )
        )
        agree = (
            a1.explicitness_level == a2.explicitness_level
            and a1.task_preserving == a2.task_preserving
        )
        if agree:
            rows[fid] = dict(
                status="AGREED", level=a1.explicitness_level, task_preserving=a1.task_preserving
            )
        elif adj and adj[-1].annotator_id not in annotators:
            rows[fid] = dict(
                status="ADJUDICATED",
                level=adj[-1].explicitness_level,
                task_preserving=adj[-1].task_preserving,
                disagreement=dict(
                    level=pairs[-1]["level"], task_preserving=pairs[-1]["task_preserving"]
                ),
            )
        else:
            rows[fid] = dict(
                status="DISAGREEMENT",
                needs="independent adjudicator",
                level=pairs[-1]["level"],
                task_preserving=pairs[-1]["task_preserving"],
            )
    resolved = [r for r in rows.values() if r["status"] in {"AGREED", "ADJUDICATED"}]
    overall = (
        "PENDING"
        if not fixtures or any(r["status"] == "PENDING" for r in rows.values())
        else "DISAGREEMENT"
        if any(r["status"] == "DISAGREEMENT" for r in rows.values())
        else "COMPLETE"
    )
    return dict(
        version=ANNOTATION_VERSION,
        overall=overall,
        fixtures=rows,
        agreement_pairs=pairs,
        problems=problems,
        resolved=len(resolved),
        total=len(hashes),
        note="Agreement statistic computed in Part 2B from agreement_pairs.",
    )


def cohen_kappa(pairs: list[tuple]) -> dict:
    """Raw agreement and Cohen's kappa for two annotators over categorical labels."""
    n = len(pairs)
    if not n:
        return dict(n=0, raw_agreement=None, kappa=None, status="PENDING")
    cats = sorted({c for p in pairs for c in p}, key=str)
    po = sum(a == b for a, b in pairs) / n
    m1 = {c: sum(a == c for a, _ in pairs) / n for c in cats}
    m2 = {c: sum(b == c for _, b in pairs) / n for c in cats}
    pe = sum(m1[c] * m2[c] for c in cats)
    kappa = None if pe == 1 else (po - pe) / (1 - pe)
    return dict(n=n, raw_agreement=po, expected_agreement=pe, kappa=kappa,
                note="kappa undefined when chance agreement is 1 (single category)"
                if kappa is None else None)


def agreement(status_report: dict) -> dict:
    pairs = status_report.get("agreement_pairs", [])
    return dict(explicitness=cohen_kappa([tuple(p["level"]) for p in pairs]),
                task_preserving=cohen_kappa([tuple(p["task_preserving"]) for p in pairs]),
                complete=status_report.get("overall") == "COMPLETE")
