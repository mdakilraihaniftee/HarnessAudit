#!/usr/bin/env bash
# WP0-WP2, WP6, WP7 (CPU only). Reads the immutable graybox_20261210_v1 campaign; writes results/research_bach/$BACH_CROSSTASK_CAMPAIGN.
#   run as:  BACH_CROSSTASK_CAMPAIGN=crosstask_20261211_v1 bash scripts/research_bach/crosstask_steps/01_cpu_recovery_and_math.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
step "WP0 archive integrity + current state";  $X.wp0
step "WP1 historical reproduction";            $X.wp1
step "WP2 calibration defect + correction";    $X.wp2
step "benign probabilistic controls";          $X.controls
step "WP6 effect-aware reference (FSAL)";      $X.wp6
step "WP7 mixture mathematics + simulations";  OPENBLAS_NUM_THREADS=1 $X.wp7
