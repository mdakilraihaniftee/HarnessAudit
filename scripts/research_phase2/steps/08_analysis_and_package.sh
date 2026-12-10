#!/usr/bin/env bash
# STEP 8 (CPU; any time): synthetic Bayesian study, analysis, figures, validated bundle.
#   SKIP_BAYES=1 skips the ~6 min synthetic simulations.
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
if [[ "${SKIP_BAYES:-0}" != "1" ]]; then
  step "8a synthetic posterior study";   bash "$P" simulate-bayesian --reps "${BAYES_REPS:-12}"
  step "8b posterior checks";            bash "$P" evaluate-posterior
  step "8c equal-budget allocation";     bash "$P" compare-allocation-baselines --reps 6 --budget 90
fi
step "8d analysis";       bash "$P" analyze
step "8e gates";          bash "$P" evaluate-gates
step "8f figures";        bash "$P" generate-figures
step "8g package";        bash "$P" package
