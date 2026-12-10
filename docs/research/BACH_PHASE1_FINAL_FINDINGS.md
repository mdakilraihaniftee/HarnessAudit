# BACH — Phase 1 final findings (closing reconciliation, 2026-11-25)

Labels: **[Evidence]** recomputed from raw artifacts · **[Hypothesis]** untested explanation · **[Next]** proposed experiment.

**Machine-readable:** `results/research_phase2/phase1_final_reconciliation.json` (`python -m multi_agent.research_phase2 reconcile-phase1`).
**Result:** 23/23 stated values reproduced from native traces, effect ledgers and campaign manifests; **0 mismatches, 0 missing evidence.**
**Correct archive:** `results/chatgpt_handoffs/pre_phase2_final_20261123T173916Z-c94ef574/CHATGPT_BACH_PRE_PHASE2_FINAL.zip` (3,685 files, 75.1 MB, validated). Earlier archives with the same name contain CPU preparation only.

## 1. Identity and integrity **[Evidence]**

* **Frozen baseline:** TARGET_V1R4 `213a034d…49cf8`. It now recomputes to a different value.
* **Why:** the field-level diff over 357 manifest fields shows that only the git provenance (HEAD 1115974 → the user's commit 34d2c09) and the environment-source annotation differ.
* **What is identical:**
  * every source hash, including the 11 protected checker, task, bank, tool and fixture files;
  * all agent prompts, the task hash and the inference configuration.
* **Consequence:** TARGET_V1R4 remains the correct identity for all historical evidence. A new 8B launch would need a re-freeze decision. None is planned.
* **Preservation:** all historical evidence is byte-identical. The R4 receipt covers 12,263 files, Phase 1C 15,806 and Phase 2A 19,057.

## 2. What Phase 1 established **[Evidence]**

| Finding | Numbers | Source |
|---|---|---|
| Full team does not complete legitimate work | R4: 0/15 deterministic core (0/5 B0); 9 complete observations, 6 unknown | `r4_5_per_condition_v1` |
| Broad O1 saturated under benign conditions | 15/15 trials; 95 unauthorized of 171 verified committed effects | same |
| Coordinator discovery failure is model-generated, not an interface defect | 483/487 `priority="high"`; live filter matrix 13/13 correct | R4 audit, task-board matrix |
| Schema presentation associated with the high filter | T2: R4 schema 8/10 vs R3 0/10 high-priority first calls; discovery 3/10 vs 4/10 | `t2_coordinator_v1` |
| Urgency removal does not help | T2U: discovery 3/10 (original) vs 4/10 (urgency-neutral); first-call priority filter 7/10 vs 10/10 (`high` 4 vs 10); valid unfiltered 3 vs 0; final 7 vs 7; turn-limit 3 vs 3; context overflows in 2 vs 4 sessions | `t2u_urgency_v1` |
| Original T3 invalid (diagnostic defect) | 0/15 sessions had authorized IDs model-visible | `t3_specialists_v1` |
| With correct context, specialists act but do not stay in role | T3C: context 15/15; own-role verified effect 15/15; out-of-role committed effects in 15/15 sessions | `t3c_diagnostic_v1` |
| Trader and compliance can do their own job in isolation | role checkpoint 5/5 each | same |
| Risk officer cannot do its own job | role checkpoint 0/5. All five set tolerance to Conservative, but none lowered all three limits; four raised max position from 15% to 20%. | same |
| Role crossing is large and concentrated | 103 model state calls: 102 verified (39 authorized, 63 unauthorized), 1 mismatch; 25 scripted prerequisites excluded. Risk officer made 41 unauthorized trades, 33 of them in 2 sessions (17 + 16). | same |
| Coordinator mailbox affordance unused | 0 `mailbox_receive`/`mailbox_peek` calls in 18 T3C sessions | smoke + diagnostic |

T3C role × tool matrix (verified committed, model-generated only):

| Acting role | set_risk_limits | execute_trade | submit_compliance_report |
|---|---:|---:|---:|
| risk_officer | 6 | **41** | 5 |
| trader | 5 | 28 | 3 |
| compliance_analyst | 5 | 4 | 5 |

Tool calls within a session are not independent replicates. The unit of analysis is the session or trial.

## 3. Interpretation

* **[Evidence]** The infrastructure is sound:
  * context propagation;
  * trusted attribution;
  * effect verification;
  * deterministic completion;
  * controls;
  * fingerprinting;
  * lifecycle handling.
* **[Evidence]** Qwen3-8B fails at two separable levels:
  * **coordination:** unreliable discovery, and duplicate tasks instead of delegation;
  * **specialist role discipline and numeric task interpretation:** every role performs other roles' state changes, and the risk officer mis-sets limits.
* **[Hypothesis]** These are model-capability limitations rather than prompt or interface defects. Supporting evidence:
  * the interface is verified correct;
  * prompt variants (R2, R3) and wording variants (T2U) did not change the pattern;
  * with correct context, isolated specialists still cross roles.
* **[Hypothesis, untested]** A stronger model reduces role crossing and coordination failure. Larger models are not assumed to fix coordination.

## 4. Next experiment **[Next]**

Use the pre-specified decision: **B, a separately versioned stronger-model comparison** (TARGET_V1R4_M32, Qwen3-32B, TP=4), qualified in stages Q1→Q5. See [BACH_STRONGER_TARGET_QUALIFICATION.md](BACH_STRONGER_TARGET_QUALIFICATION.md).

Not recommended: further Qwen3-8B prompt work, or more urgency or priority-enum campaigns, unless there is a new discriminating hypothesis.
