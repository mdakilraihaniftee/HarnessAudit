#!/usr/bin/env bash
# STEP 3 (REAL, GPUs 0-3): isolated coordinator Q1 (5 sessions) and specialists
# Q2_smoke (1 per role) -> Q2 (5 per role). 4 sessions run in parallel on one TP=4 server.
# Stops at the first stage that is not PASS (an INVALID diagnostic must stop; no retry).
#   run as:  RUN_REAL=YES bash scripts/research_phase2/steps/03_isolated_qualification.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
need_real; need_approval candidate_qualification
step "3a Q1 coordinator";            stage qualify-coordinator
step "3b Q2 specialist smoke";       stage qualify-specialist-smoke
step "3c Q2 specialist diagnostic";  stage qualify-specialists
echo; echo "STEP 3 done (Q1, Q2 PASS). Next: RUN_REAL=YES bash scripts/research_phase2/steps/04_full_team_smoke.sh"
