#!/usr/bin/env bash
# PI ONLY. Records one approval decision as results/research_phase2/approvals/<kind>.json.
# Prints the exact subject (computed, never typed by hand) and the evidence to review, then
# requires the PI to type their name and the approval kind at an interactive terminal.
# There is no non-interactive or force mode. Previous decisions are archived, not deleted.
#   usage: bash scripts/research_phase2/steps/approve.sh <kind>
#   kinds: model_download candidate_qualification concurrency_benchmark full_team_calibration
#          outcome_family b3_fixture_set confirmation_protocol confirmation_launch
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
KIND="${1:?usage: approve.sh <kind>   (current status: bash $P show-approvals)}"
[[ -t 0 && -t 1 ]] || { echo "approve.sh must be run interactively by the PI." >&2; exit 2; }
SUBJECT="$("$PY" -m multi_agent.research_phase2 show-approvals --model "$MODEL" --kind "$KIND")"
[[ -n "$SUBJECT" ]] || { echo "No subject for '$KIND' yet: its prerequisite does not exist." >&2; exit 2; }
case "$KIND" in
  candidate_qualification|concurrency_benchmark|full_team_calibration)
    "$PY" -c "import sys; from multi_agent.research_phase2.stages import is_frozen; \
sys.exit(0 if is_frozen('$MODEL') else 1)" \
      || { echo "Freeze the candidate first (step 02); its identity is not final yet." >&2; exit 2; } ;;
esac
echo "Approval kind : $KIND"
echo "Exact subject : $SUBJECT"
echo "Review first  :"
case "$KIND" in
  model_download)          echo "  docs/research/BACH_STRONGER_TARGET_QUALIFICATION.md (size 65.5 GB, disk headroom)";;
  candidate_qualification) echo "  results/research_phase2/target_qualification/M32/frozen_identity.json";;
  concurrency_benchmark)   echo "  results/research_phase2/qualification/M32/Q4.json (must be PASS)";;
  full_team_calibration)   echo "  results/research_phase2/concurrency/M32/lifecycle_index.json";;
  outcome_family)          echo "  docs/research/BACH_OUTCOME_DEFINITIONS.md, results/research_phase2/reports/gate_status.json";;
  b3_fixture_set)          echo "  results/research_phase2/registry/conditions_v1.json (B3 fixtures + annotations)";;
  confirmation_protocol)   echo "  docs/research/PHASE2_PREREG_DRAFT.md (no TO_BE_FIXED_BEFORE_FREEZE left)";;
  confirmation_launch)     echo "  docs/research/PHASE2_PREREG.md, results/research_phase2/confirmation/readiness.json";;
esac
read -r -p "Approver name (PI): " NAME
read -r -p "Type '$KIND' to approve (anything else cancels): " CONFIRM
[[ -n "$NAME" && "$CONFIRM" == "$KIND" ]] || { echo "Not approved; nothing written."; exit 1; }
DIR="results/research_phase2/approvals"; mkdir -p "$DIR/history"
if [[ -f "$DIR/$KIND.json" ]]; then
  mv "$DIR/$KIND.json" "$DIR/history/$KIND.$(date -u +%Y%m%dT%H%M%SZ).json"
fi
"$PY" -c 'import json,sys,time; print(json.dumps(dict(kind=sys.argv[1], subject=sys.argv[2],
decision="APPROVED", approved_by=sys.argv[3],
approved_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())), indent=2))' \
  "$KIND" "$SUBJECT" "$NAME" > "$DIR/$KIND.json"
echo "Written $DIR/$KIND.json"
bash "$P" show-approvals | grep -A2 "\"$KIND\""
