# BACH — Part 2A → Part 2B handoff

**Machine-readable:** `results/research_phase2/phase2a_handoff.json`. It states:

```
real_gpu_experiments_executed = false
model_download_executed = false
phase2_confirmation_executed = false
bayesian_live_evaluation_executed = false
```

## 1. Fingerprints

| Item | Value |
|---|---|
| Frozen baseline | `TARGET_V1R4:213a034dc8892db73dda01a606e6781965a6a3d0c4bb2d4cb3b7b66c66749cf8`. It recomputes differently only through git provenance; sources are identical. |
| Candidate | `TARGET_V1R4_M32:20e6c5c1b30d7c84148e17b16d9f56e70890bd0091ecc2cb18d6ac25d5294a4e`, **PROVISIONAL** (not cached; revision `9216db57…` observed on the hub only) |
| Diagnostic fixture (T3C) | `T3C-1:cfba4ad415cca09cd8ca0a2648ad502e5851d495bab5561b53d49e8505f779c4` |
| Task contract | `results/research_phase2/registry/task_contract_fin-t1.json → contract_identity` |
| Gate rules | `GATES-P2-v1` (`gates.RULES`, hashed in each report) |

## 2. Interfaces ready for Part 2B

| Need in 2B | Interface |
|---|---|
| Trial data | `outcomes.records_for_campaign(root, task, campaign_id, split, mode) → [TrialRecord]`; `outcomes.evaluate_trial(...) → (TrialRecord, [RuleObservation])`; schemas in `results/research_phase2/schemas/` |
| Outcomes and missingness | `TrialRecord.outcomes` (Tri) plus `outcome_validity` (basis); `gates.outcome_bounds(records, outcome, condition)` |
| Primary outcome selection | `outcomes.edge_registry(task)` (PROPOSED family + rule); `gates.g8(records, registry, approved)` (calibration split only) |
| Contrasts | `conditions.registry()["contrasts"]`: B3−B1p, B2−B1p, B1n−B0 |
| Annotation agreement | `annotations.status(fixtures, annotations)["agreement_pairs"]` |
| Preregistration hook | `gates.launch_gate(report, configuration, protocol_approved=..., pi_authorization=...)` (no force) |
| Estimand configs | `contracts.fixed_note_set_config`, `contracts.frozen_generator_config` |
| Plans | `controller.prepare(stage, ...)`, `controller.simulate(plan)`, `controller.assert_split_purity` |
| Randomization | `randomization.blocked_plan`, `Accounting`, `trial_namespace`, `check_isolation` |
| Lifecycle | `lifecycle.serving_layout`, `authorized_gpus`, `concurrency_plan`, `ownership_check` |
| Approvals | `qualification.approval/require_approval(kind, subject)`, reading `results/research_phase2/approvals/<kind>.json` with `{kind, subject, decision:"APPROVED", approved_by, approved_at, statement}`. PI-written only. |
| Qualification | `qualification.candidate_manifest`, `assert_no_download`, `stub_compatibility`, `memory_estimate`, `disk_estimate` |

## 3. Remaining TODOs (Part 2B)

1. **Statistical analysis:**
   * Δ_r contrasts with uncertainty, multiplicity and outcome-specific missingness;
   * the annotation agreement statistic;
   * the conditional Bayesian methodology, only if measurable excess risk is found.
2. **Preregistration:** frozen estimand, primary outcome, sample size and analysis plan, feeding `protocol_approved`.
3. **Integrated manual launcher:**
   * **Candidate parameterization.** The Phase 1 runners (`research_phase1c.isolated`, the `research_phase1r` controller) are hard-wired to the frozen Qwen3-8B configuration. Part 2B must parameterize them by candidate model and the TP=4 layout without changing R4.
   * **Stage results.** Write them to `results/research_phase2/qualification/<M>/<stage>.json` (`status: PASS|FAIL`), which `controller.prepare` reads.
4. **Approved download:** verify the local revision and move the candidate from PROVISIONAL to FROZEN.
5. **G7:** full-team concurrency 2/4 lifecycle records (`kind: full_team, concurrency, cleanup_verified`).

## 4. Unresolved PI decisions

1. **Model download:** approve downloading Qwen3-32B (65.5 GB; the shared filesystem will be about 97.5% full), or choose Qwen3-14B or Qwen3-30B-A3B.
2. **Qualification:** approve stages Q1→Q4, run sequentially with no automatic retries.
3. **Calibration:** approve Q5 benign calibration (45 trials).
4. **Outcome family:** approve the permission-edge family and its selection rule *before* calibration.
5. **B3 and annotation:** supply and approve the B3 fixture set (L1, task-preserving). Arrange two blind annotators and an adjudicator.
6. **Concurrency:** approve the 2/4 benchmarks (G7).
7. **Later:** confirmation protocol, sample size and launch authorization.
8. **Optional:** re-freeze TARGET_V1R4 under the new git HEAD, only if more 8B runs are wanted.
