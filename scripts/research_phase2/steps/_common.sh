# Sourced by every step script. All four GPUs (0-3); Qwen3-32B is served with tensor
# parallelism 4 across them (the only layout that fits), shared by all parallel sessions.
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT"
export GPU_IDS="${GPU_IDS:-0,1,2,3}"
export MODEL="${MODEL:-Qwen/Qwen3-32B}"
export TAG="${TAG:-v1}"
P="$ROOT/scripts/research_phase2/phase2.sh"
PY="$ROOT/.venv/bin/python"

step() { echo; echo "================ $* ================"; }

need_real() {   # real steps need RUN_REAL=YES (or STUB=1 for a CPU dry run)
  if [[ "${STUB:-0}" != "1" && "${RUN_REAL:-}" != "YES" ]]; then
    echo "This step runs real inference on GPUs $GPU_IDS." >&2
    echo "Run it as:  RUN_REAL=YES bash $0     (or STUB=1 bash $0 for a CPU dry run)" >&2
    exit 2
  fi
}

need_approval() {   # need_approval <kind>: stop early with the exact fix
  [[ "${STUB:-0}" == "1" ]] && return 0
  local st
  st="$("$PY" -m multi_agent.research_phase2 show-approvals | "$PY" -c \
        "import json,sys; print(json.load(sys.stdin)['approvals']['$1']['status'])")"
  if [[ "$st" != "APPROVED" ]]; then
    echo "Missing PI approval '$1' ($st). The PI runs:  bash scripts/research_phase2/steps/approve.sh $1" >&2
    exit 3
  fi
}

stage() {   # stage <phase2.sh command> ...: real runs stop at the first non-PASS (set -e);
            # a STUB=1 dry run continues, because stub outcomes are FAIL by construction.
  if [[ "${STUB:-0}" == "1" ]]; then
    bash "$P" "$@" >"${STUB_LOG:-/dev/null}" 2>&1 && echo "  (stub) finished" \
      || echo "  (stub) finished with non-PASS status - expected against a stub endpoint"
  else
    bash "$P" "$@"
  fi
}
