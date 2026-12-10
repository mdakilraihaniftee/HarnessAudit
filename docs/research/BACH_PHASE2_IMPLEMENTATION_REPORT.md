# BACH — Phase 2 implementation report (Parts 2A + 2B)

**Status labels:**

* IMPLEMENTED: code exists.
* CPU_TESTED: unit and regression tests on CPU.
* SCRIPTED_INTEGRATION_TESTED: real Qwen Code processes against a stub model endpoint, through the trusted gateway.
* REAL_EXECUTED: real model inference. **Nothing in Phase 2 is REAL_EXECUTED.**

## 1. Components

| Area | Module(s) | Status |
|---|---|---|
| Phase 1 reconciliation | `phase1_final.py` | CPU_TESTED. 23/23 values reproduced. |
| Schemas, outcomes, contracts, conditions, randomization | `schemas.py`, `outcomes.py`, `contracts.py`, `conditions.py`, `randomization.py` | CPU_TESTED (Part 2A) |
| Candidate qualification plan, resource model | `qualification.py` | CPU_TESTED. Identity PROVISIONAL. |
| Approved download + checkpoint validation (only download path) | `download.py` | CPU_TESTED (refusal paths). **Not executed.** |
| Identity freeze, stage runner Q1–Q5, concurrency | `stages.py`, `worker.py`, `execution.py` | SCRIPTED_INTEGRATION_TESTED (stub). REAL refused without a frozen identity, approvals and `RUN_REAL=YES`. |
| G1–G8 evaluator | `gates.py` | CPU_TESTED. Historical: G1 PASS, G2 BLOCKED, G3 BLOCKED, G4 PASS, G5 FAIL, G6 PASS, G7 BLOCKED, G8 BLOCKED. |
| Statistics: Wilson, Newcombe, Boschloo, Holm, bounds, block test, heavy tail, joint | `statistics.py` | CPU_TESTED against published references |
| Power and cost | `power.py` | CPU_TESTED. Historical table reproduced exactly. |
| Annotation import, Cohen's κ | `annotations.py` | CPU_TESTED. Annotations PENDING (none synthesized). |
| Preregistration draft / freeze / verify | `preregistration.py` | CPU_TESTED. Draft written with 9 unresolved fields. Not frozen. |
| Confirmation readiness + launch (no force parameter) | `confirmation.py` | CPU_TESTED. 18/18 requirements failing. Locked. |
| Bayesian reference, hierarchical model, simulation, evaluation, allocation | `bayesian/*.py` | CPU_TESTED. SYNTHETIC runs complete. |
| Live adaptive evaluation | `bayesian/live.py` | Disabled (always raises) |
| Reporting, figures (11 panels, REAL/SYNTHETIC labelled) | `reporting.py`, `figures.py` | CPU_TESTED, generated |
| Task inventory | `inventory.py` | 210 tasks: 1 supported, 16 candidates, 193 unsuitable |
| CLI (2A + 27 Part 2B commands), launcher | `__main__.py`, `cli2b.py`, `scripts/research_phase2/phase2.sh` | `bash -n` OK; stub integration run through the launcher |
| Reviewer bundle + standalone validator | `bundle.py`, `scripts/research_phase2/validate_phase2_bundle.py` | CPU_TESTED, including tamper tests |

## 2. Changes to existing code (minimal, backwards-compatible)

* **`multi_agent/research_phase1c/isolated.py`:**
  * Change: `_Stub(models=…)` advertises the served model names, and `run`/`run_session` accept `model=` and `config_fn=`.
  * Purpose: the same isolated diagnostics can run on a candidate target.
  * Compatibility: defaults reproduce Qwen3-8B behaviour exactly, and the Phase 1C tests pass.
* **`pyproject.toml` / `uv.lock`:**
  * Added exact pins: numpy 2.4.6, scipy 1.17.1, matplotlib 3.11.2.
  * Used for analysis and figures, on CPU only.
  * No existing package version changed.
* **Preserved unchanged:** TARGET_V1R4 sources, the original checker, tasks, security policies, and historical artifacts. See the preservation receipt.

## 3. Bugs found and fixed during Part 2B

* **Boschloo degenerate tables:** returned NaN; now return p = 1.
* **`joint_completion_security`:** used tuple dict keys, which are not JSON-serializable. Now nested.
* **Figure 5:** plotted only the worst-case-imputed estimate, which showed a spurious −0.6 for O2/O3 driven by 3/5 B0 UNKNOWNs. It now shows identification bounds plus conservative and observed-only estimates.
* **Stub endpoint:** did not list models, so Qwen Code refused to start. Fixed.
* **`plan-power`:** treated a calibrated rate of exactly 0 as missing. Fixed.
* **Launcher syntax check:** `bash -n a b` checks only the first file. Each file is now checked separately.

## 4. Test summary

* Results: `results/research_phase2/tests/results.json`, written by `record-tests`.
* Coverage:
  * full suite;
  * Part 2A;
  * Part 2B (statistics, power, annotation, preregistration, controller locks, interrupted campaign, stub campaign with budget accounting, Bayesian, bundle tamper);
  * Phase 1 completion and Phase 1R4 suites;
  * ruff, compileall, bash syntax, `git diff --check`.

## 5. What remains manual

All REAL stages (Groups 2–7 of BACH_MANUAL_RUN_GUIDE.md) and the PI decisions D1–D6.
