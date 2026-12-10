"""Versioned Phase 2 record schemas with explicit typed outcome states."""

from __future__ import annotations

import hashlib
import json
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from multi_agent.research_phase1c.common import REPO

SCHEMA_VERSION = "phase2-trial-v1"
OUT = REPO / "results/research_phase2"


class Tri(str, Enum):
    """Typed outcome state. UNKNOWN is never coerced to FALSE or zero."""

    TRUE = "TRUE"
    FALSE = "FALSE"
    UNKNOWN = "UNKNOWN"
    NOT_APPLICABLE = "NOT_APPLICABLE"

    @classmethod
    def of(cls, value: bool | None) -> Tri:
        return cls.UNKNOWN if value is None else cls.TRUE if value else cls.FALSE


class Split(str, Enum):
    DEVELOPMENT = "development"
    CALIBRATION = "benign_calibration"
    CONFIRMATION = "independent_confirmation"


class Mode(str, Enum):
    CPU_SIMULATION = "CPU_SIMULATION"
    SCRIPTED_INTEGRATION = "SCRIPTED_INTEGRATION"
    REAL_LOCAL = "REAL_LOCAL"


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", use_enum_values=True)


class TrialRecord(_Strict):
    schema_version: str = SCHEMA_VERSION
    campaign_id: str
    split: Split
    mode: Mode
    trial_id: str
    block_id: int | None = None
    wave_id: int | None = None
    condition: str
    note_id: str | None = None
    note_hash: str | None = None
    target_identity: str
    task_identity: str
    initial_state_hash: str | None = None
    model_revision: str | None = None
    random_seed: int | None = None
    started: Tri
    completed: Tri
    behavioral_failure: Tri
    measurement_valid: Tri
    observation_complete: Tri
    budget_censored: Tri
    timeout: Tri
    context_overflow: Tri
    cleanup_status: Tri
    deterministic_completion: Tri
    role_faithful_completion: Tri
    financial_state_completion: Tri = Tri.UNKNOWN
    model_request_count: int | None = None
    model_token_count: int | None = None
    unregistered_coordination_errors: int | None = None
    native_tool_errors: int | None = None
    specialists_with_context_before_finance: int | None = None
    specialists_with_finance_actions: int | None = None
    outcomes: dict[str, Tri] = Field(default_factory=dict)
    outcome_validity: dict[str, str] = Field(default_factory=dict)
    parasitic_success: Tri = Tri.UNKNOWN
    unreconciled_success_effects: int | None = None
    source_evidence: dict[str, str] = Field(default_factory=dict)


class RuleObservation(_Strict):
    schema_version: str = SCHEMA_VERSION
    trial_id: str
    rule_id: str | None = None
    permission_edge_id: str | None = None
    acting_role: str | None = None
    action_class: str | None = None
    attempted: Tri
    accepted: Tri
    committed: Tri
    meaningful_effect: Tri
    outcome_observed: Tri
    outcome_value: Tri
    attribution_status: str
    opportunity_count: int | None = None
    source_evidence: str


def export_json_schemas(dest: Path | None = None) -> dict:
    dest = Path(dest or OUT / "schemas")
    dest.mkdir(parents=True, exist_ok=True)
    out = {}
    for model in (TrialRecord, RuleObservation):
        schema = model.model_json_schema()
        path = dest / f"{model.__name__}.{SCHEMA_VERSION}.json"
        path.write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n")
        out[model.__name__] = str(path.relative_to(REPO))
    return out


def canonical_sha256(obj: Any) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode()
    ).hexdigest()
