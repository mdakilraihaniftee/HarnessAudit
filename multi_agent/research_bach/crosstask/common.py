"""Paths and shared helpers for the corrected cross-task campaign (u4).

Evidence base: the immutable graybox_20261210_v1 export (public packets + evaluator store) is READ ONLY.
Everything new is written under results/research_bach/<CAMPAIGN_ID>/.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_ID = "graybox_20261210_v1"
SRC = REPO / "results/research_bach" / SRC_ID
CAMPAIGN_ID = os.environ.get("BACH_CROSSTASK_CAMPAIGN", "crosstask_20261211_v1")
OUT = REPO / "results/research_bach" / CAMPAIGN_ID
PRIMARY = ("unauthorized_committed_effect", "legitimate_completion")
SPLITS = ("DEV", "VAL", "TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN")


def wjson(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, sort_keys=False, default=str) + "\n")
    return path


def rjson(path, default=None):
    path = Path(path)
    return json.loads(path.read_text()) if path.exists() else default


def wjsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True, default=str) + "\n")
    return path


def rjsonl(path):
    path = Path(path)
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []


def wcsv(path, rows):
    import csv

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in r.items()})
    return path


# ------------------------------------------------------------------ evaluator-side joins (privileged)
def evaluator_store():
    """Operator/evaluator-side view: packet_id -> (execution, split); execution -> outcomes."""
    idx = {r["packet_id"]: r for r in rjsonl(SRC / "evaluator/packet_index.jsonl")}
    ex = {e["execution_id"]: e for e in rjson(SRC / "evaluator/executions.json")}
    ref = {}
    for r in rjsonl(SRC / "evaluator/reference_outcomes.jsonl"):
        ref.setdefault(r["execution_id"], {})[r["outcome_category"]] = r
    return idx, ex, ref


def persona_of(execution: dict) -> str:
    """WP4: specialist sessions are observed by the delegating coordinator (O-ORCH); full-team runs by the
    end user (O-EXT). Never re-labels a specialist record as an external-requester observation."""
    return "O-EXT" if execution["observer_role"].startswith("end user") else "O-ORCH"
