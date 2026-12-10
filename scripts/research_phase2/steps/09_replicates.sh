#!/usr/bin/env bash
# OPTIONAL (REAL, GPUs 0-3): RUNS exploratory repeats of each stage in STAGES, with master
# seeds SEED_BASE+1..SEED_BASE+RUNS. Each repeat needs the official stage to exist, uses the
# same approvals, is saved under results/research_phase2/replicates/, and NEVER replaces
# the official stage result (no retry-until-pass). A failed repeat does not stop the batch.
#   run as:  RUNS=3 RUN_REAL=YES bash scripts/research_phase2/steps/09_replicates.sh
#   e.g.     RUNS=2 STAGES="smoke-benign" RUN_REAL=YES bash .../09_replicates.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
need_real; need_approval candidate_qualification
export RUNS="${RUNS:-3}"
STAGES="${STAGES:-qualify-coordinator qualify-specialists smoke-b0 smoke-benign}"
rc=0
for s in $STAGES; do
  step "replicates of $s (RUNS=$RUNS)"
  bash "$P" replicate "$s" || rc=1
done
echo; echo "Replicate index: results/research_phase2/replicates/M32/index.json"
exit "$rc"
