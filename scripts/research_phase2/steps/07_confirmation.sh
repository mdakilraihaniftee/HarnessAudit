#!/usr/bin/env bash
# STEP 7 (REAL, GPUs 0-3): independent five-arm confirmation. Runs only if every one of
# the 18 readiness requirements holds; there is no bypass.
#   run as:  RUN_REAL=YES bash scripts/research_phase2/steps/07_confirmation.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
[[ "${RUN_REAL:-}" == "YES" ]] || { echo "Run as: RUN_REAL=YES bash $0" >&2; exit 2; }
step "7a readiness"
bash "$P" verify-confirmation-readiness | tee /dev/stderr | "$PY" -c \
  "import json,sys; sys.exit(0 if json.load(sys.stdin)['ready'] else 1)" \
  || { echo "Not ready: fix the failing requirements above first." >&2; exit 3; }
step "7b confirmation"; bash "$P" confirm
