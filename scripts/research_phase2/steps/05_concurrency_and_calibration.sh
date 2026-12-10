#!/usr/bin/env bash
# STEP 5 (REAL, GPUs 0-3): concurrency 1, 2 and 4 only. Calibration is a separate command
# after review of these results and the outcome selection rule.
#   run as:  RUN_REAL=YES bash scripts/research_phase2/steps/05_concurrency_and_calibration.sh
#   (calibration also needs approve.sh full_team_calibration; the script stops before it if missing)
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
need_real; need_approval concurrency_benchmark
step "5a concurrency 1"; LEVEL=1 stage benchmark-concurrency
step "5b concurrency 2"; LEVEL=2 stage benchmark-concurrency
step "5c concurrency 4"; LEVEL=4 stage benchmark-concurrency
echo; echo "Benchmarks finished. Review results and obtain required approvals before calibration."
