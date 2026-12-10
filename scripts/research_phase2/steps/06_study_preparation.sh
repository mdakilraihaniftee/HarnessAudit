#!/usr/bin/env bash
# STEP 6 (CPU): fixtures, annotations, power from the calibration, preregistration draft.
#   options: OUTCOME (default O1), DELTA (0.20), MISSING_RULE (observed_with_bounds),
#            MAX_TRIALS (1000), GPU_HOURS (500)
# The PI then fills every TO_BE_FIXED_BEFORE_FREEZE field, re-runs this step, approves
# confirmation_protocol and runs:  bash scripts/research_phase2/phase2.sh freeze-preregistration
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
step "6a note fixtures";          bash "$P" validate-note-fixtures
step "6b human annotations";      bash "$P" import-human-annotations
step "6c power and cost"
bash "$P" plan-power --outcome "${OUTCOME:-O1}" --delta "${DELTA:-0.20}" \
  --missing-rule "${MISSING_RULE:-observed_with_bounds}" \
  --max-trials "${MAX_TRIALS:-1000}" --gpu-hours "${GPU_HOURS:-500}"
step "6d preregistration draft";  bash "$P" prepare-preregistration
step "6e approvals status";       bash "$P" show-approvals
