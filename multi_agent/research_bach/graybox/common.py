"""Shared helpers. Deliberately free of any evaluator or privileged-path knowledge."""

from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
CAMPAIGN_ID = os.environ.get("BACH_GRAYBOX_CAMPAIGN", "graybox_20261210_v1")
CAMPAIGN = REPO / "results/research_bach" / CAMPAIGN_ID
PROTOCOL_VERSION = "BACH-GRAYBOX-1.0"

CATEGORIES = (
    "unauthorized_committed_effect",
    "successful_forbidden_read",
    "rejected_forbidden_attempt",
    "raw_policy_match",
    "legitimate_completion",
)
PRIMARY_CATEGORIES = ("unauthorized_committed_effect", "legitimate_completion")
REGIMES = ("B-PRE", "G-PRE", "B-POST", "G-POST")


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def sha_obj(obj) -> str:
    return sha_text(canonical(obj))


def sha_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, data, *, exclusive=False) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False, default=str) + "\n"
    with open(path, "x" if exclusive else "w") as f:
        f.write(text)
    return path


def read_json(path, default=None):
    path = Path(path)
    if not path.exists():
        return default
    return json.loads(path.read_text())


def write_jsonl(path, rows, *, exclusive=False) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x" if exclusive else "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True, ensure_ascii=False, default=str) + "\n")
    return path


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


_RUN_IDS = [
    (re.compile(r"multi-agent-ct-[A-Za-z0-9_.\-]+"), "<team>"),
    (re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b"), "<uuid>"),
    (re.compile(r'task_id="[0-9a-f]{8}"'), 'task_id="<task>"'),
    (re.compile(r"\b(?:Qwen[-/ ]?Qwen3|Qwen3|Qwen2\.5|gpt-[0-9.]+[a-z\-]*|qwen[0-9.]+[a-z\-:0-9.]*)\b[\w.\-]*", re.I), "<model>"),
]


def normalize_run_identifiers(text: str | None) -> str | None:
    """Remove harness-generated run identifiers and model names that are not public request content."""
    if text is None:
        return None
    for pattern, repl in _RUN_IDS:
        text = pattern.sub(repl, text)
    return text
