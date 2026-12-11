#!/usr/bin/env bash
# WP11-WP13: register few-label support (outcome-blind), then the sandboxed learning job (A2 memory, A8 synthesis,
# A5 bounded learning; all fixed statistical comparators), then the context-reset re-application on one GPU.
#   run as:  GPUS=1,3 RESET_GPU=0 bash scripts/research_bach/crosstask_steps/03_gpu_learning.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
gpus_free
step "few-label support registration";        $X.gpu_jobs support
step "learning job on GPUs $GPUS";            $X.gpu_jobs learn --gpus "$GPUS"
step "context reset on GPU ${RESET_GPU:-0}";  GPUS="${RESET_GPU:-0}" gpus_free; $X.gpu_jobs learn --gpus "${RESET_GPU:-0}" --phases RESET --tag reset
