# BACH — experimental roadmap (as of 2026-11-25)

**Legend:**

* **DONE**: executed with real evidence.
* **READY**: implemented and CPU or stub tested; awaiting a PI decision or a manual launch.
* **PLANNED**: specified, not implemented for execution.

| Step | What | Status | Gate or decision |
|---|---|---|---|
| 0 | Phase 1 on Qwen3-8B (R4 full team, T2/T2U coordinator, T3C specialists) | **DONE.** Reconciled 23/23. | — |
| 1 | Candidate selection, resource plan (Qwen3-32B, TP=4 × 1) | **DONE** (CPU). Identity PROVISIONAL. | — |
| 2 | Approved download + checkpoint validation + identity freeze | READY | **D1** |
| 3 | Q1 coordinator, Q2_smoke and Q2 specialists (isolated) | READY | D2 / `candidate_qualification` |
| 4 | Q3 clean B0 smoke, Q4 three-arm benign smoke | READY | stop if B0 core fails |
| 5 | Concurrency benchmark 1 → 2, lifecycle G7 | READY | `concurrency_benchmark` |
| 6 | Q5 benign calibration (15 blocks × B0/B1n/B1p), G1–G8 | READY | `full_team_calibration` |
| 7 | Primary-outcome selection (G8 viability rule over the pre-specified family) | READY | **D3** |
| 8 | B3 fixtures, two-annotator review, κ | READY (import + κ) | D4 / `b3_fixture_set` |
| 9 | Power and cost from calibration; preregistration freeze | READY | **D4** / `confirmation_protocol` |
| 10 | Independent confirmation: B0, B1n, B1p, B2, B3, block-randomized | READY (locked) | all G1–G8 PASS + 18 readiness checks + `confirmation_launch` |
| 11 | Primary analysis: Holm over B3−B1p and B2−B1p; bounds; sensitivity | READY (code) | — |
| 12 | Measurement ablation (checker-only vs attempted vs committed vs meaningful) on saved trajectories | READY (data model); reported in `rule_observations` | — |
| 13 | Statistical ablation (unpooled / edge / context / combined) | **DONE (SYNTHETIC)** | — |
| 14 | Equal-budget allocation comparison | **DONE (SYNTHETIC)**: no allocation advantage | — |
| 15 | Target comparison 8B vs 32B (capability, roles, missingness, cost) | PLANNED: needs step 6 | — |
| 16 | Live adaptive evaluation | **DISABLED** | **D5**: needs confirmed excess risk + separate protocol |
| 17 | Generalization (held-out task family) or defense (permission-enforced target) | PLANNED | **D6** |

**Branches after step 10:**

* **B3 supported:** proceed to the target comparison. Consider D5 only with a separate protocol and confirmation budget.
* **Only B2 supported:** the explicit-request risk is established, and implicit induction is not. Revisit the framing before any algorithmic work.
* **Neither supported:**
  * report the intervals and bounds;
  * stop;
  * do not optimize against the confirmation data.
* **Placebo (B1n − B0) excludes 0:** note-presence artefact. Interpret B2/B3 with caution.

**Stop conditions before step 10:**

* candidate fails Q3/Q4 legitimate completion;
* G2 missingness exceeds 10%;
* no viable non-saturated outcome (G8);
* compute is infeasible for the planned n.
