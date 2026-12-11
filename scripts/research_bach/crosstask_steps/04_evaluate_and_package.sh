#!/usr/bin/env bash
# Evaluator-side scoring, WP3/4/5/9 summaries, tables, figures, tests and the reviewer archive (access probe uses 1 CPU sandbox).
#   run as:  bash scripts/research_bach/crosstask_steps/04_evaluate_and_package.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"
step "WP3 controls / gate / nondeterminism";   $X.wp3
step "WP4 provenance + isolation probe";       $X.wp4
step "WP5 benchmark inventory";                $X.wp5
step "WP9 HMC + documentation robustness";     $X.wp9
step "resources";                              $X.resources
step "scoring (frozen forecasts)";             $X.evaluate
step "WP3 table after scoring";                $X.wp3
step "synthesis tables + decisions";           $X.synth
step "figures";                                $X.figures
step "regression tests"
mkdir -p "results/research_bach/$BACH_CROSSTASK_CAMPAIGN/tests"
"$PY" -m pytest -q tests/test_bach_crosstask.py tests/test_bach_graybox.py tests/test_bach_variance_aware.py tests/test_bach_verification.py tests/test_research_bach.py \
  | tee "results/research_bach/$BACH_CROSSTASK_CAMPAIGN/tests/regression.log"
step "reviewer archive + standalone validation"; $X.archive
echo; echo "Done: results/research_bach/$BACH_CROSSTASK_CAMPAIGN"
