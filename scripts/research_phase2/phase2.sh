#!/usr/bin/env bash
# BACH Phase 2 integrated launcher (Parts 2A + 2B).
#   CPU commands never start a model. Real-inference commands need RUN_REAL=YES and the
#   stage's PI approvals; they never retry, never reuse an output folder, and always
#   re-analyze and re-package afterwards (also on failure). The model download is the
#   only network-fetching command and needs a PI approval file plus CONFIRM_DOWNLOAD=YES.
#   Confirmation stays locked until every readiness requirement holds; there is no bypass.
set -uo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"
PY="$ROOT/.venv/bin/python"
CMD="${1:-}"; shift || true
export HA_INFERENCE_MODE=local_only HA_ALLOW_MODEL_DOWNLOAD=false
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
unset OPENROUTER_API_KEY OPENAI_API_KEY ANTHROPIC_API_KEY 2>/dev/null || true
GPU_IDS="${GPU_IDS:-0,1,2,3}"
MODEL="${MODEL:-Qwen/Qwen3-32B}"
TAG="${TAG:-v1}"
SEED_BASE="${SEED_BASE:-0}"   # replicate i uses master seed SEED_BASE+i (official runs use 0)
cli() { "$PY" -m multi_agent.research_phase2 "$@"; }

post_run() {   # always executed after a real run, success or failure
  cli analyze --model "$MODEL" >/dev/null 2>&1 || true
  cli evaluate-gates --model "$MODEL" || true
  cli generate-figures >/dev/null 2>&1 || true
  cli package || true
}

run_once() {  # run_once <cli-command> [args...]  (no post-run)
  if [[ "${STUB:-0}" == "1" ]]; then   # CPU dry run of the same code against a stub endpoint
    cli "$@" --model "$MODEL" --gpu-ids "$GPU_IDS" --tag "$TAG" --stub; return $?
  fi
  if [[ "${RUN_REAL:-}" != "YES" ]]; then
    echo "Real inference on GPUs $GPU_IDS: re-run with RUN_REAL=YES (review prior results first)." >&2
    exit 2
  fi
  cli "$@" --model "$MODEL" --gpu-ids "$GPU_IDS" --tag "$TAG"
}

real() {      # real <cli-command> [args...]  (one run, then analyze/gates/figures/package)
  local rc=0
  run_once "$@" || rc=$?
  [[ "${STUB:-0}" == "1" ]] || post_run
  return "$rc"
}

replicate() { # replicate <stage-command> [args...]: RUNS exploratory repeats, seeds 1..RUNS
  local stage="$1"; shift
  local n="${RUNS:?set RUNS=<number of exploratory replicates>}" base_tag="$TAG" rc=0 i
  for ((i = 1; i <= n; i++)); do
    echo "=== replicate $i/$n of $stage (seed $((SEED_BASE + i)), tag ${base_tag}-rep$i)"
    TAG="${base_tag}-rep$i" run_once "$stage" --replicate --seed "$((SEED_BASE + i))" "$@" \
      || rc=1          # a failed replicate is data, not a reason to stop the batch
  done
  [[ "${STUB:-0}" == "1" ]] || post_run
  return "$rc"
}

case "$CMD" in
  transition-*)        cli "$CMD" "$@" ;;
  # ---------------- group 1: preparation (CPU)
  verify-cpu)
    cli audit-phase1 && cli validate-contracts >/dev/null && cli validate-note-fixtures \
      && cli import-human-annotations >/dev/null && cli qualification-report \
      && cli prepare-preregistration && cli plans >/dev/null && cli evaluate-gates \
      && "$PY" -m pytest -q -p no:cacheprovider tests/test_research_phase2a.py tests/test_research_phase2b.py ;;
  test-cpu)            cli record-tests ;;
  test-statistics)     "$PY" -m pytest -q -p no:cacheprovider tests/test_research_phase2b.py -k "stat or power or annotation or prereg" ;;
  test-simulation)     "$PY" -m pytest -q -p no:cacheprovider tests/test_research_phase2b.py -k "bayes or simulation or allocation" ;;
  audit-phase1)        cli audit-phase1 ;;
  validate-contracts)  cli validate-contracts ;;
  inspect-model-cache) cli inspect-model-cache ;;
  model-resource-plan) cli qualification-report ;;
  # ---------------- group 2: authorized model setup
  download-model)      cli download-model --model "$MODEL" ;;     # needs approval + CONFIRM_DOWNLOAD=YES
  validate-model)      cli validate-model --model "$MODEL" ;;
  freeze-candidate)    cli freeze-candidate --model "$MODEL" ;;
  gpu-preflight)       "$PY" -m multi_agent.research_phase1c gpu-preflight --gpu-ids "$GPU_IDS" ;;
  # ---------------- groups 3-5: qualification, concurrency, calibration (REAL)
  qualify-coordinator|qualify-specialist-smoke|qualify-specialists|smoke-b0|smoke-benign)
                       real "$CMD" ;;
  benchmark-concurrency)
    LEVEL="${LEVEL:?set LEVEL=1, 2 or 4}"
    real benchmark-concurrency --level "$LEVEL" --seed "${SEED:-0}" ;;
  calibrate-benign)    real calibrate-benign --concurrency "${CONCURRENCY:?set CONCURRENCY=1|2|4 (the qualified configuration)}" ;;
  replicate)           # exploratory repeats; never replace the official stage result
    STAGE="${1:?usage: RUNS=N phase2.sh replicate <qualify-coordinator|qualify-specialists|smoke-b0|smoke-benign|calibrate-benign>}"; shift
    case "$STAGE" in
      calibrate-benign) replicate "$STAGE" --concurrency "${CONCURRENCY:?set CONCURRENCY}" "$@" ;;
      qualify-coordinator|qualify-specialist-smoke|qualify-specialists|smoke-b0|smoke-benign)
                        replicate "$STAGE" "$@" ;;
      *) echo "replicate: unsupported stage $STAGE" >&2; exit 2 ;;
    esac ;;
  stub-integration)    # CPU: the same stage code against a stub endpoint (never a result)
    for s in qualify-coordinator qualify-specialist-smoke smoke-b0; do
      cli "$s" --stub --model "$MODEL" || true; done ;;
  evaluate-gates)      cli evaluate-gates --model "$MODEL" ;;
  show-approvals)      cli show-approvals --model "$MODEL" "$@" ;;   # read-only
  # ---------------- group 6: scientific study preparation (PI decisions)
  validate-note-fixtures)   cli validate-note-fixtures ;;
  import-human-annotations) cli import-human-annotations ;;
  plan-power)          cli plan-power --model "$MODEL" "$@" ;;
  prepare-preregistration)  cli prepare-preregistration ;;
  freeze-preregistration)   cli freeze-preregistration ;;
  verify-confirmation-readiness) cli verify-confirmation-readiness --model "$MODEL" --gpu-ids "$GPU_IDS" ;;
  # ---------------- group 7: independent confirmation (locked)
  confirm)             [[ "${STUB:-0}" != "1" ]] || { echo "confirm has no stub mode" >&2; exit 2; }
                       real confirm ;;
  # ---------------- Bayesian methodology (CPU, SYNTHETIC)
  simulate-bayesian)   cli simulate-bayesian "$@" ;;
  evaluate-posterior)  cli evaluate-posterior ;;
  compare-allocation-baselines) cli compare-allocation-baselines "$@" ;;
  # ---------------- group 8: analysis and packaging
  analyze)             cli analyze --model "$MODEL" ;;
  generate-figures)    cli generate-figures ;;
  package)             cli package ;;
  *)
    echo "usage: $0 <command>  (see docs/research/BACH_MANUAL_RUN_GUIDE.md)" >&2
    exit 2 ;;
esac
