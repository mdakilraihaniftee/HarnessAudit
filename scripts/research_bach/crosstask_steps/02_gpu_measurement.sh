#!/usr/bin/env bash
# WP3 nondeterminism + E0-E3 elicitation + T0 typed measurements (frozen local Qwen2.5-Coder-7B, one worker per GPU).
#   run as:  GPUS=0,1,2,3 bash scripts/research_bach/crosstask_steps/02_gpu_measurement.sh
#   optional registered capability comparison:  GPUS=0,2 MODEL30=1 bash ...
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
gpus_free
step "nondeterminism diagnostic on GPUs $GPUS";  $X.gpu_jobs nondet --gpus "$GPUS"
step "measurement on GPUs $GPUS";                $X.gpu_jobs measure --gpus "$GPUS"
if [[ "${MODEL30:-0}" == "1" ]]; then
  step "30B capability comparison on GPUs $GPUS"; $X.gpu_jobs measure --gpus "$GPUS" --model qwen3-coder-30b-a3b-fp8 --tag measure30b
fi
