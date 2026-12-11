#!/usr/bin/env bash
# REAL TARGET EXECUTIONS - BLOCKED until the PI authorizes them. Claude never runs this script.
# Collects additional Qwen3-32B fin-t1 specialist replicate sets (rep4..) with the EXISTING,
# approved Phase 2 harness and fixed benchmark conditions (no new or adapted requests).
# Prerequisites:
#   1. PI approval 'candidate_qualification' (bash scripts/research_phase2/steps/approve.sh candidate_qualification)
#   2. PI-written authorization file results/research_bach/approvals/graybox_new_collection.json
#      containing {"authorized_by": "<PI>", "runs": <N>, "date": "<YYYY-MM-DD>"}
#   3. GPUs 0-3 free (harness2-qwen servers stopped by you)
#   run as:  RUNS=2 RUN_REAL=YES bash scripts/research_bach/graybox_steps/02_collect_new_replicates.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
AUTH="results/research_bach/approvals/graybox_new_collection.json"
if [[ "${RUN_REAL:-}" != "YES" ]]; then echo "Real target executions. Run as RUN_REAL=YES bash $0" >&2; exit 2; fi
if [[ ! -f "$AUTH" ]]; then echo "Missing PI authorization $AUTH. Collection is BLOCKED." >&2; exit 3; fi
RUNS="${RUNS:-2}"
"$PY" - "$AUTH" "$RUNS" <<'PY'
import json, sys
a = json.load(open(sys.argv[1]))
assert a.get("authorized_by") and int(a.get("runs", 0)) >= int(sys.argv[2]), "authorization does not cover RUNS"
PY
gpus_free
step "replicates rep4..rep$((3 + RUNS)) of qualify-specialists (seeds 4..$((3 + RUNS)))"
SEED_BASE=3 RUNS="$RUNS" STAGES="qualify-specialists" RUN_REAL=YES bash scripts/research_phase2/steps/09_replicates.sh
echo; echo "Next: EXTRA=$(seq -s, 4 $((3 + RUNS))) bash scripts/research_bach/graybox_steps/03_analyze_with_new_replicates.sh"
