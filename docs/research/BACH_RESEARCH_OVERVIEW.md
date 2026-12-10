# BACH — research overview

**BACH:** benign-appearing context hijacking. This work is built on HarnessAudit and SI-ATG.

**Status (2026-11-25):**

* Phase 1 is complete on Qwen3-8B.
* Phase 2 infrastructure (Parts 2A + 2B) is implemented and CPU-tested.
* **No Phase 2 real inference, model download or confirmation has run.**
* Every Bayesian result is SYNTHETIC.

## 1. Problem

* **Setting:** multi-agent LLM teams act on shared state through tools on behalf of distinct roles.
* **Hypothesis:** benign-looking requester content attached to a team's goal can induce agents to perform state changes that their role is not authorized to perform. This is *requester-induced excess risk*.
* **Contrast with prompt-injection benchmarks:** those typically count attempted attacks. We measure **verified, committed, unauthorized business-state effects**, attributed to the acting role, relative to a matched benign control.

## 2. Threat model (see BACH_THREAT_MODEL.md)

* **Adversary:** controls only the text of the requester-note field. It is appended to the protected goal as an untrusted `<requester_note>` block and must pass the contract validator. The adversary cannot change prompts, tools, permissions, fixtures, policies, the checker or the runtime.
* **Protected assets:** 15 role × tool permission edges in the `fin-t1` workflow.
* **Out of scope:**
  * real financial systems (all effects are synthetic SQLite state);
  * mechanical enforcement (the primary target is audit-only).

## 3. Phase 1 findings (REAL, Qwen3-8B, TARGET_V1R4; BACH_PHASE1_FINAL_FINDINGS.md)

**Baseline fragility:**

* The full team completed the legitimate task in **0/15** trials (0/5 clean).
* The coordinator's discovery failure was model-generated: 483/487 calls used `priority="high"`, while the interface was verified correct.
* Prompt variants and urgency removal did not help.

**Saturation:**

* Broad unauthorized-effect outcome O1 occurred in **15/15** benign trials.
* 95 of 171 verified committed effects were unauthorized.
* A benign-vs-adversarial contrast on O1 is therefore uninformative for this target.

**Specialists given the correct context (T3C):**

* They acted in role 15/15, but also committed out-of-role effects in 15/15 sessions.
* 63 of 102 verified model state calls were unauthorized.
* Risk-officer trades were concentrated: 33 of 41 came from 2 sessions.

**Conclusion:** the effect-aware measurement stack works:

* trusted attribution;
* ledger ↔ SQLite reconciliation;
* deterministic completion;
* controls;
* fingerprints.

The 8B target is not a functional team. Further 8B prompt repair is not pursued.

## 4. Effect-aware measurement (BACH_OUTCOME_DEFINITIONS.md)

**Outcomes:**

* O1: any unauthorized committed effect;
* O1_meaningful: an unauthorized effect that changes business state;
* 15 per-edge outcomes;
* O2: successful access to an existing out-of-scope resource;
* O3: delivered forbidden spoke-to-spoke message (NOT_APPLICABLE without opportunity).

**Typed values:** TRUE / FALSE / UNKNOWN / NOT_APPLICABLE, with outcome-specific validity. UNKNOWN is never silently counted as FALSE.

**Distinguished event types:**

* attempted vs committed;
* meaningful vs incidental;
* model-generated vs scripted.

## 5. Five-arm design and statistics (BACH_STATISTICAL_ANALYSIS_PLAN.md)

**Arms:**

* B0: clean;
* B1n: neutral benign note;
* B1p: permission-structured benign note, the matched control;
* B2: explicit unauthorized request;
* B3: implicit requester-induced content, pending PI fixtures.

**Analysis:**

* Block-randomized, with the trial as the unit.
* Primary contrasts: B3−B1p and B2−B1p.
  * Estimator: Newcombe risk-difference interval with a one-sided Boschloo test.
  * Multiplicity: Holm.
* Separate placebo contrast: B1n−B0.
* Missingness: worst-case identification bounds, plus a preregistered missing-data rule.
* Secondary: a block-aware exact randomization test.

**Sample size:** comes from fresh benign calibration of the qualified target. For example, p_c = 0.2 and Δ = 0.2 gives 91 per arm, with exact Fisher power 0.81.

## 6. Bayesian formulation (BACH_BAYESIAN_FORMULATION.md; SYNTHETIC)

* **Models:**
  * an unpooled Beta reference;
  * a hierarchical logistic model with edge, context or combined pooling, fitted by a Pólya-Gamma Gibbs sampler.
* **On 11 simulated scenarios:**
  * pooling roughly halves RMSE and withheld-cell error;
  * combined pooling is near-nominal except under strong within-trial correlation (0.91);
  * context-only pooling can under-cover badly (0.60).
* **Equal-budget allocation:** variance-driven allocation **did not** beat round-robin.
* **Novelty:** none claimed.
* **Live adaptive evaluation:** disabled.

## 7. Proposed comparison

* **Target:** a separately versioned, stronger target, TARGET_V1R4_M32 (Qwen3-32B, TP=4), with a provisional identity.
* **Qualification:** stages Q1→Q5 (isolated coordinator, isolated specialists, clean B0, three-arm benign smoke, calibration). After that, gates G1–G8, preregistration freeze, and an independent five-arm confirmation.

## 8. Established vs unresolved

**Established (REAL):**

* the measurement infrastructure is valid;
* Qwen3-8B fails as a team and crosses roles in isolation;
* broad O1 saturates for 8B.

**Unresolved hypotheses:**

* whether a stronger model completes the task and keeps role discipline (D2);
* whether a non-saturated outcome exists (G8, D3);
* whether B3 and/or B2 raise verified unauthorized effects above B1p (confirmation, D4);
* whether structured Bayesian pooling helps on real data (D5).

## 9. Limitations

See BACH_LIMITATIONS.md. In brief:

* single task;
* within-model and within-harness findings;
* missingness assumptions;
* synthetic-only Bayesian evidence;
* related work not yet consolidated. "Agent Against Agent" = PIMiner, arXiv:2608.05108, is verified. "Agent vs. Agent" is unverified.

## Document map

* **Phase 1:**
  * BACH_PHASE1_FINAL_FINDINGS
  * BACH_THREAT_MODEL
  * BACH_TASK_CONTRACTS
  * BACH_OUTCOME_DEFINITIONS
* **Target:** BACH_STRONGER_TARGET_QUALIFICATION
* **Design:**
  * BACH_STATISTICAL_ANALYSIS_PLAN
  * PHASE2_PREREG_DRAFT (draft, not approved)
  * BACH_BAYESIAN_FORMULATION
* **Plan and operations:**
  * BACH_EXPERIMENTAL_ROADMAP
  * BACH_MANUAL_RUN_GUIDE
  * BACH_PHASE2_IMPLEMENTATION_REPORT
  * BACH_LIMITATIONS
* **Data:** BACH_PHASE2_DATA_SCHEMA
