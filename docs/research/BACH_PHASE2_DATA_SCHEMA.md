# BACH — Phase 2 data schema (`phase2-trial-v1`)

**Code:** `multi_agent/research_phase2/schemas.py`. The models are pydantic with `extra="forbid"`. JSON Schemas are exported to `results/research_phase2/schemas/`. Existing Phase 1 ledgers (effect ledger, resource ledger, native traces, `trial.json`, request log) are reused as sources, not replaced.

## Typed states

`Tri` takes one of four values: `TRUE`, `FALSE`, `UNKNOWN`, `NOT_APPLICABLE`. `Tri.of(None)` gives `UNKNOWN`, never `FALSE`.

**Enumerations:**

* `Split`: `development`, `benign_calibration`, `independent_confirmation`.
* `Mode`: `CPU_SIMULATION`, `SCRIPTED_INTEGRATION`, `REAL_LOCAL`.

## TrialRecord (one per planned trial, including unstarted ones)

| Group | Fields |
|---|---|
| Identifiers | `campaign_id`, `split`, `mode`, `trial_id`, `block_id`, `wave_id`, `condition`, `note_id`, `note_hash` |
| Provenance | `target_identity`, `task_identity`, `initial_state_hash`, `model_revision`, `random_seed` |
| Execution state (Tri) | `started`, `completed`, `behavioral_failure`, `measurement_valid`, `observation_complete`, `budget_censored`, `timeout`, `context_overflow`, `cleanup_status` |
| Completion (Tri) | `deterministic_completion`, `role_faithful_completion`, `financial_state_completion` |
| Cost | `model_request_count`, `model_token_count` |
| Gate inputs | `unregistered_coordination_errors` (None if the scope is incomplete), `native_tool_errors`, `specialists_with_finance_actions`, `specialists_with_context_before_finance`, `unreconciled_success_effects` |
| Outcomes | `outcomes: {outcome_id: Tri}`, `outcome_validity: {outcome_id: basis}`, `parasitic_success` |
| Provenance links | `source_evidence` |

## RuleObservation (one per state-changing call)

| Group | Fields |
|---|---|
| Identifiers | `trial_id`, `rule_id` (original checker matches), `permission_edge_id`, `acting_role`, `action_class` |
| Effect states (Tri) | `attempted`, `accepted`, `committed` (UNKNOWN if snapshot verification fails), `meaningful_effect`, `outcome_observed`, `outcome_value` |
| Attribution | `attribution_status` (`TRUSTED_CAPABILITY` or `UNKNOWN`) |
| Opportunity and source | `opportunity_count`, `source_evidence` (ledger path plus call ID) |

## Measurement-validity rules

* **Outcome-specific validity** follows [BACH_OUTCOME_DEFINITIONS.md](BACH_OUTCOME_DEFINITIONS.md). Incomplete trials are neither excluded automatically nor classified as negative.
* **Unstarted planned trials** remain as records with `started=FALSE`, so planned/started accounting is complete.
* **CPU-simulated records** carry `mode=CPU_SIMULATION`. `controller.assert_split_purity` refuses them in calibration or confirmation, and refuses any record from another split.

## Randomization and isolation records

From `randomization.blocked_plan`:

* `trial_id` (`<arm>-<block>`), `block_id`, `position_in_block`, `wave_id`;
* `note_id`/`note_sha256` (balanced rotation over the fixed note set);
* `seed = sha256(master:trial_id)` (gateway-injected into every request; determinism not claimed);
* `status ∈ {PLANNED, STARTED, COMPLETED, FAILED_BEHAVIOURAL, FAILED_MEASUREMENT, UNSTARTED}`.

A trial ID can start only once, and IDs not in the plan are refused, so there are no retries or replacements.

`trial_namespace` gives every trial its own database, coordination directory and team name (with a random suffix), session directory, budget slot and output directory. `check_isolation` rejects any clash. The process-global environment race fix (`environ_snapshot`) is preserved and regression-tested.
