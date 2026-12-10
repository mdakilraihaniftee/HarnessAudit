#!/usr/bin/env bash
# BACH Phase 2A — CPU-only pipeline. Never downloads models, never starts a model server,
# never runs inference. Real execution arrives only with the Part 2B integrated launcher.
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"
PY="$ROOT/.venv/bin/python"
export HA_INFERENCE_MODE=local_only HA_ALLOW_MODEL_DOWNLOAD=false
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
unset OPENROUTER_API_KEY OPENAI_API_KEY ANTHROPIC_API_KEY 2>/dev/null || true
cli() { "$PY" -m multi_agent.research_phase2 "$@"; }

case "${1:-all}" in
  reconcile)      cli reconcile-phase1 ;;
  qualification)  cli qualification-report ;;
  registries)     cli registries ;;
  plans)          cli plans ;;
  gates)          cli historical-gates ;;
  preservation)   cli verify-preservation ;;
  tests)          cli record-tests ;;
  handoff)        cli handoff ;;
  all)
    cli reconcile-phase1
    cli qualification-report
    cli registries
    cli plans
    cli historical-gates
    cli verify-preservation
    cli record-tests
    cli handoff ;;
  *)
    echo "usage: $0 {all|reconcile|qualification|registries|plans|gates|preservation|tests|handoff}" >&2
    exit 2 ;;
esac
