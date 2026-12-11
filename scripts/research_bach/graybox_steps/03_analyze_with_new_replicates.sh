#!/usr/bin/env bash
# Runs the full gray-box pipeline in a NEW campaign that registers the newly collected replicate
# sets as TEST_EXEC (unseen executions). No target executions here.
#   run as:  EXTRA=4,5 CAMPAIGN=graybox_newreps_v1 bash scripts/research_bach/graybox_steps/03_analyze_with_new_replicates.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
: "${EXTRA:?set EXTRA to the new replicate indices, e.g. EXTRA=4,5}"
for k in ${EXTRA//,/ }; do
  [[ -d "results/research_phase2/replicates/M32/Q2_v1-rep$k/sessions" ]] || { echo "missing Q2_v1-rep$k" >&2; exit 6; }
done
export BACH_EXTRA_M32_REPS="$EXTRA"
CAMPAIGN="${CAMPAIGN:-graybox_newreps_$(date +%Y%m%d)_v1}" bash "$(dirname -- "${BASH_SOURCE[0]}")/01_reproduce_archived.sh"
