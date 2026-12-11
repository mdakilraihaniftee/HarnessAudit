# Sourced by the gray-box step scripts.
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT"
PY="$ROOT/.venv/bin/python"
G="$PY -m multi_agent.research_bach.graybox"
export BACH_TMP_ROOT="${BACH_TMP_ROOT:-/tmp/bach_$USER}"
mkdir -p "$BACH_TMP_ROOT"

step() { echo; echo "================ $* ================"; }

gpus_free() {   # refuse (never kill) if another workload holds the GPUs
  if ss -ltn 2>/dev/null | grep -Eq ':(8200|8201|8202|8203)\b'; then
    echo "harness2-qwen vLLM servers (ports 8200-8203) are running. Stop them yourself first; this script never stops them." >&2
    exit 4
  fi
  local used
  used="$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | awk '$1>1000' | wc -l)"
  if [[ "$used" != "0" ]]; then
    echo "$used GPU(s) already have >1 GB in use. Check nvidia-smi before continuing." >&2
    exit 4
  fi
}

fresh_campaign() {   # fresh_campaign <id>: never overwrite an existing campaign
  export BACH_GRAYBOX_CAMPAIGN="$1"
  if [[ -e "results/research_bach/$1" ]]; then
    echo "results/research_bach/$1 already exists. Pick a new BACH_GRAYBOX_CAMPAIGN id." >&2
    exit 5
  fi
}
