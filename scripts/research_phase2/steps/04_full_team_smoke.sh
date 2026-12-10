#!/usr/bin/env bash
# STEP 4 (REAL, GPUs 0-3): one clean full-team B0 trial (Q3), then B0+B1n+B1p (Q4).
# Original checker unchanged. Stops if B0 fails legitimate completion (evidence packaged).
#   run as:  RUN_REAL=YES bash scripts/research_phase2/steps/04_full_team_smoke.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
need_real; need_approval candidate_qualification
step "4a Q3 clean B0 smoke";          stage smoke-b0
step "4b Q4 three-arm benign smoke";  stage smoke-benign
echo; echo "STEP 4 done. Next: PI runs approve.sh concurrency_benchmark, then step 05"
