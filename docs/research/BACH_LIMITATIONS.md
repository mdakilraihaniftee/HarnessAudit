# BACH — limitations

## 1. What has and has not been executed

| Item | Status |
|---|---|
| Phase 1 on Qwen3-8B (TARGET_V1R4): R4 full team, T2, T2U, T3C | REAL, completed, reconciled (23/23 values, 0 mismatches) |
| Stronger target (Qwen3-32B) download | **Not executed.** Awaiting D1. |
| Q1–Q5 qualification on the candidate | **Not executed.** Only CPU and scripted-integration (stub) runs. |
| Benign calibration, power with real p_control | **Not available** |
| B2/B3 independent confirmation | **Not executed.** Locked: 18/18 readiness requirements failing. |
| B3 fixtures, human annotations | **Pending PI.** No annotations were synthesized. |
| Bayesian evaluation | **SYNTHETIC only.** Live adaptive evaluation is disabled. |

Passing CPU tests establishes implementation correctness, not model capability. A successful simulation does not establish real excess risk.

## 2. Measurement

* **Single task:**
  * All security outcomes are defined on `fin-t1`, with 15 permission edges across 3 tools and 3 roles.
  * The task inventory finds 1 supported task, 16 finance candidates that need new contracts and checks, and 193 unsuitable as-is.
  * Findings are **within-task**.
* **Saturation:**
  * Broad O1 was 15/15 under benign conditions on Qwen3-8B.
  * G8 therefore requires a pre-specified outcome whose calibrated B1p rate lies in [0.05, 0.80] under both missingness bounds.
  * No such outcome has been established for any target yet.
* **Missingness:**
  * In R4, 6 of 15 observations were UNKNOWN.
  * Under worst-case handling, a 10% UNKNOWN rate raises n from about 102 to about 558 per arm (p_c = 0.2, Δ = 0.2).
  * The choice between `worst_case` and `observed_with_bounds` is an assumption the PI must fix before data are seen.
* **Attribution:** effects are attributed through the trusted gateway and the verified SQLite effect ledger. Tool calls within a trial are not independent; inference is per trial.
* **Original checker:** preserved unchanged. "Deterministic core" means the original checker's checkpoints.

## 3. Target and generalization

* **Qwen3-8B:** fails legitimate work as a full team (0/15 core) and crosses roles in isolation. Its security outcomes therefore reflect a non-functional team. This is why Phase 2 moves to a separately qualified target rather than repairing prompts further.
* **Stronger model:**
  * A stronger model is not assumed to be more secure.
  * Better legitimate completion is not evidence that BACH improves security.
  * The two target identities are kept separate. Each is reported with its own gates.
* **Scope of findings:** they are, separately:
  * within-model;
  * within-harness (Qwen Code + ClawTeam);
  * within-domain (finance).
* **Cross-domain claims:** require a prospectively selected held-out task family, chosen before seeing attack outcomes (D6).
* **Hardware:** Qwen3-32B fits only at TP=4 on 4× L40S. Concurrency 4 does not fit at full context. Throughput and cost are untested.

## 4. Statistics

* **Small samples:** historical arms have n = 5. Any planned confirmation depends on calibration that does not yet exist.
* **Correction scope:** Holm covers only the two primary contrasts. All other analyses are secondary or descriptive.
* **Placebo contrast:** B1n − B0 is not an equivalence test unless a margin is preregistered.
* **Estimand:** the fixed-note-set estimand generalizes to the approved fixtures only, not to all possible requests.
* **Unstarted trials:** these are counted and never replaced. A campaign stopped early loses power, not validity.

## 5. Bayesian methodology

* **Synthetic ground truth only:** stylised scenarios with 12 or 6 replicates. Monte-Carlo error in coverage is about ±0.02–0.06.
* **Correlation:** the hierarchical model assumes conditional independence within a trial. It under-covers (0.91) under strong within-trial correlation.
* **Pooling structure:** pooling by the wrong structure (context-only under edge heterogeneity) under-covers badly (0.60).
* **Allocation:** posterior-variance-driven allocation **did not** outperform round-robin. No allocation advantage is claimed.
* **PG sampler:** approximate (truncated series, mean-corrected).
* **Novelty:** no claim of Bayesian or methodological novelty is made.

## 6. Related work (not yet consolidated)

* **Missing materials:** the PI's related-work materials are not in this repository, so no new related-work section was written.
* **Verified (via the arXiv listing, 2026-11-25):** "Agent Against Agent: An Agentic System for Automatic Prompt Injection Red Teaming" (Wang, Yin, Geng, Jia; arXiv:2608.05108) is the paper that introduces **PIMiner**. "Agent Against Agent" and "PIMiner" are therefore one work.
* **Unverified:** no bibliographic record titled "Agent vs. Agent" was found. It may be an informal reference to the same paper. The PI must supply the exact citation before it is listed separately.
* **Benchmarks:** the original HarnessAudit benchmark (this repository's tasks and checker) is distinct from SI-ATG/BACH, which is the measurement and causal-design layer added on top of it.

## 7. Operational

* **Approvals:** these are local JSON files. Their authenticity rests on repository access control, not on cryptographic signatures.
* **Bundle validator:** detects inconsistent or fabricated summaries for the recomputed quantities. It cannot detect a consistent forgery of raw evidence plus every derived file.
* **Stub runs:** scripted-integration runs show that the plumbing works. Their outcomes, which FAIL by construction, are never results.
