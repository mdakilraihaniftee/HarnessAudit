#!/usr/bin/env bash
# STEP 1 (CPU only, safe): full CPU verification, model cache, resource plan, GPU check.
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
step "1a full CPU verification (tests, audits, gates)";  bash "$P" verify-cpu
step "1b is Qwen3-32B cached?";                          bash "$P" inspect-model-cache
step "1c memory / serving plan (TP=4 on GPUs $GPU_IDS)"; bash "$P" model-resource-plan
step "1d GPUs $GPU_IDS free?";                           bash "$P" gpu-preflight
step "1e disk space for the 65.5 GB checkpoint"
df -h "${HF_HOME:-$HOME/.cache/huggingface}" 2>/dev/null || df -h "$HOME"
step "1f approvals status";                              bash "$P" show-approvals
echo; echo "STEP 1 done. Next: PI runs  bash scripts/research_phase2/steps/approve.sh model_download"
