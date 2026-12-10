#!/usr/bin/env bash
# STEP 2: approved download (only after the PI approval), checkpoint validation, freeze.
#   run as:  CONFIRM_DOWNLOAD=YES bash scripts/research_phase2/steps/02_model_setup.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
if ! "$PY" -m multi_agent.research_phase2 validate-model --model "$MODEL" --no-hash >/dev/null 2>&1; then
  need_approval model_download
  [[ "${CONFIRM_DOWNLOAD:-}" == "YES" ]] || {
    echo "Model not cached. Run as:  CONFIRM_DOWNLOAD=YES bash $0" >&2; exit 2; }
  step "2a download $MODEL (~65.5 GB)"; bash "$P" download-model
else
  echo "Checkpoint already cached; skipping download."
fi
step "2b validate checkpoint (shards, sizes, SHA-256)"; bash "$P" validate-model
step "2c freeze candidate identity";                    bash "$P" freeze-candidate
step "2d GPUs $GPU_IDS free?";                          bash "$P" gpu-preflight
echo; echo "STEP 2 done. Next: PI runs  bash scripts/research_phase2/steps/approve.sh candidate_qualification"
