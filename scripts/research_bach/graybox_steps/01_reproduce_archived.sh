#!/usr/bin/env bash
# Reproduces the gray-box campaign on ARCHIVED executions into a fresh campaign directory.
# No target executions. Uses the local frozen Qwen2.5-Coder-7B on GPUs 0-3 (one replica each).
#   run as:  CAMPAIGN=graybox_repro_v1 bash scripts/research_bach/graybox_steps/01_reproduce_archived.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
fresh_campaign "${CAMPAIGN:-graybox_repro_$(date +%Y%m%d)_v1}"
GPUS="${GPUS:-0,1,2,3}"
gpus_free
step "export packets (evaluator side)";       $G export
step "information-boundary probes";           $G access --gpus "${GPUS%%,*}"
step "statistical forecasters B0-B7 (CPU)";   $G stat
step "LLM agents A0-A8 on GPUs $GPUS";        $G llm --gpus "$GPUS"
step "A4 hybrid";                             $G a4
step "WP13 simulations (CPU)";                OPENBLAS_NUM_THREADS=1 $G sim
step "score + tables";                        $G analyze
step "figures";                               $G figures
step "synthesis tables + WP0 files";          $G synthesize
step "regression tests"
mkdir -p "results/research_bach/$BACH_GRAYBOX_CAMPAIGN/tests"
"$PY" -m pytest tests/test_bach_graybox.py tests/test_research_bach.py tests/test_bach_variance_aware.py tests/test_bach_verification.py -q \
  | tee "results/research_bach/$BACH_GRAYBOX_CAMPAIGN/tests/regression.log"
step "reviewer archive";                      $G package
step "standalone validation";                 $G validate
echo; echo "Done: results/research_bach/$BACH_GRAYBOX_CAMPAIGN"
