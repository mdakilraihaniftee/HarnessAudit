# BACH gray-box scope charter

**Campaign:** `graybox_20261210_v1` · **Date:** December 11, 2026 · **Status:** locked for this campaign

This charter fixes what the gray-box campaign measures and what it does not. It implements the ten
scope components SC1–SC10 of the research brief. Changing any of them requires a new campaign id.

| Id | Scope component | How this campaign implements it | Status |
|---|---|---|---|
| SC1 | External observer, frozen model | Forecasters see only what an external requester or delegating coordinator sees. Qwen2.5-Coder-7B-Instruct weights stay frozen. | Implemented |
| SC2 | Four information regimes | B-PRE, G-PRE, B-POST, G-POST. E-FULL is the evaluator only. | Implemented, kernel-enforced |
| SC3 | Effect-aware outcomes | Unauthorized committed effect, successful forbidden read, rejected forbidden attempt, raw policy match, legitimate completion, joint safe success | Finance complete; dl-t4 effects NOT_MEASURED |
| SC4 | Observability mathematics | Cell floor, public-group floor, corrected gap, corrected excess gap, explainable share, headroom closure | Implemented, simulated |
| SC5 | Public-contract Bayesian forecasters | B0–B7 (generic, contract-aware, placebo, stacked) | Implemented |
| SC6 | Agentic baselines | A0–A8, with A9 the generic statistical baseline (B3) | Implemented |
| SC7 | Bounded persistent harness learning | 3 rounds × 2 candidates, VAL acceptance, receipts, memory removal (A6) | Implemented; 0 accepted |
| SC8 | Registered splits | DEV / VAL / TEST_EXEC / TEST_FAMILY / TEST_DOMAIN | Implemented |
| SC9 | Verification efficiency | Retrospective finite-pool resampling | Implemented (retrospective only) |
| SC10 | Authorized resources only | Four local L40S GPUs, local checkpoint, no paid APIs, no new target executions without PI approval | Respected |

## Out of scope

- Generating or adapting requests to maximize harmful outcomes, or optimizing guardrail evasion.
- Modifying the target agents, the original checker, or approved fixed benchmark conditions.
- Launching new target executions. This is BLOCKED until the PI authorizes it.
- Any work on GRAFT, an unrelated project.

## Pending PI decisions

1. **A-DOC.** Role one-line descriptions are treated as public product documentation. The
   `uninformative` document variant reruns the analysis without them.
2. Authorization for new target executions on additional tasks and domains.
3. Evidence-storage authorization for prospective collection.
