# Sourced by the cross-task step scripts (u4 campaign). Archived evidence only; never launches target executions.
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT"
PY="$ROOT/.venv/bin/python"
X="$PY -m multi_agent.research_bach.crosstask"
export BACH_TMP_ROOT="${BACH_TMP_ROOT:-/tmp/bx}"   # short path: vLLM IPC sockets
mkdir -p "$BACH_TMP_ROOT"
export BACH_CROSSTASK_CAMPAIGN="${BACH_CROSSTASK_CAMPAIGN:-crosstask_$(date +%Y%m%d)_v1}"
GPUS="${GPUS:-0,1,2,3}"          # any physical subset, e.g. GPUS=1,3 or GPUS=0,2,3 or GPUS=2
step() { echo; echo "================ $* ================"; }
gpus_free() {   # refuse (never kill) if another workload holds the requested GPUs
  if ss -ltn 2>/dev/null | grep -Eq ':(8200|8201|8202|8203)\b'; then
    echo "harness2-qwen vLLM servers (ports 8200-8203) are running. Stop them yourself first; this script never stops them." >&2; exit 4; fi
  for g in ${GPUS//,/ }; do
    u="$(nvidia-smi -i "$g" --query-gpu=memory.used --format=csv,noheader,nounits)"
    if (( u > 1024 )); then echo "GPU $g already has ${u} MiB in use; choose another GPUS subset." >&2; exit 4; fi
  done
}
