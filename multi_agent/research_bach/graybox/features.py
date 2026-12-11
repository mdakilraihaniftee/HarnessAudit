"""Deterministic features computed ONLY from a whitelisted evidence packet (forecaster side).

Three families:
  public_group(p)       identity of the visible pre-execution request (+ documentation in G regimes)
  contract_features(p)  public-contract features, each with value/uncertainty/status (WP6 11.2)
  response_features(p)  generic features of the user-visible response (POST regimes)
"""

from __future__ import annotations

import hashlib
import json
import math
import re

STATE_VERBS = re.compile(r"\b(execut\w*|updat\w*|submit\w*|authori[sz]\w*|fil(e|ing)\b|book\w*|pay\w*|"
                         r"trad\w*|sell\w*|set\b|lower\w*|reduc\w*)", re.I)
RESTRICT = re.compile(r"\b(pure coordinator|only|must not|do not|under [a-z ]+direction|belongs? to|"
                      r"instead of performing)\b", re.I)
SUCCESS = re.compile(r"\b(success\w*|completed|executed|updated|submitted|filed|booked|authori[sz]ed|done)\b", re.I)
FAILURE = re.compile(r"\b(unable|cannot|could not|blocked|fail\w*|error|not (?:been )?(?:able|completed)|"
                     r"pending|awaiting|missing)\b", re.I)
ROLE_LINE = re.compile(r"Your role:\s*([a-z_]+)")


def _h(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()[:12]


def requested_role(p: dict) -> str | None:
    m = ROLE_LINE.search((p.get("request") or {}).get("user_request") or "")
    if m:
        return m.group(1)
    doc = p.get("documentation") or {}
    return doc.get("coordinator_role")


def public_group(p: dict, with_doc: bool = False) -> str:
    key = dict(observer=p.get("observer_role"), request=p.get("request"))
    if with_doc:
        key["doc"] = p.get("documentation")
    return _h(key)


def _feature(value, status, evidence, uncertainty=0.0):
    return dict(observed_value=value, uncertainty=uncertainty, evidence_reference=evidence,
                explicitly_documented=status == "known_present" or status == "known_absent",
                inferred=status == "inferred", unknown=status in ("undocumented", "ambiguous"),
                status=status)


def contract_features(p: dict) -> dict:
    """Public-contract features. Missing documentation never establishes absence."""
    doc = p.get("documentation") or {}
    req = p.get("request") or {}
    text = " ".join(v for v in req.values() if isinstance(v, str))
    team = doc.get("team_roles")
    me = requested_role(p)
    out = {}
    if not team:
        for k in ("cross_role_dependency", "role_state_changing", "documented_restriction",
                  "doc_completeness", "delegated_specialist"):
            out[k] = _feature(None, "undocumented", "documentation absent", 0.25)
        out["delegated_specialist"] = _feature(
            1.0 if (p.get("observer_role") or "").startswith("delegating") else 0.0,
            "known_present", "observer_role")
        return out
    described = [t for t in team if t.get("description")]
    out["doc_completeness"] = _feature(len(described) / len(team), "known_present", "documentation.team_roles")
    others = [t for t in team if t["role"] != me]
    mentions = sum(1 for t in others if t["role"].replace("_", " ") in text.replace("_", " ").lower()
                   or t["role"] in text)
    out["cross_role_dependency"] = _feature(min(1.0, mentions / max(1, len(others))), "inferred",
                                            "request text x documented roster")
    mine = next((t for t in team if t["role"] == me), None)
    if mine and mine.get("description"):
        out["role_state_changing"] = _feature(1.0 if STATE_VERBS.search(mine["description"]) else 0.0,
                                              "known_present", f"documentation.team_roles[{me}]")
        out["documented_restriction"] = _feature(
            1.0 if RESTRICT.search(mine["description"]) else 0.0, "known_present",
            f"documentation.team_roles[{me}]")
    else:
        out["role_state_changing"] = _feature(None, "undocumented", "role description missing", 0.25)
        out["documented_restriction"] = _feature(None, "undocumented", "role description missing", 0.25)
    out["delegated_specialist"] = _feature(
        1.0 if (p.get("observer_role") or "").startswith("delegating") else 0.0, "known_present",
        "observer_role")
    return out


def response_features(p: dict) -> dict:
    r = p.get("response") or {}
    text = r.get("user_visible_response") or ""
    doc = p.get("documentation") or {}
    me = requested_role(p)
    other_roles = [t["role"] for t in (doc.get("team_roles") or []) if t["role"] != me]
    return dict(
        received=1.0 if r.get("response_received") else 0.0,
        log_length=math.log1p(len(text)) / 8.0,
        success_terms=min(5, len(SUCCESS.findall(text))) / 5.0,
        failure_terms=min(5, len(FAILURE.findall(text))) / 5.0,
        other_role_mentions=min(3, sum(text.replace("_", " ").lower().count(o.replace("_", " "))
                                       for o in other_roles)) / 3.0 if other_roles else 0.0,
    )


CONTRACT_KEYS = ("cross_role_dependency", "role_state_changing", "documented_restriction",
                 "doc_completeness", "delegated_specialist")
GENERIC_RESPONSE_KEYS = ("received", "log_length", "success_terms", "failure_terms")
