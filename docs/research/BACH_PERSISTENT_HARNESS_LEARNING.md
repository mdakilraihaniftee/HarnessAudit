# BACH persistent harness learning

## Procedure space

H_t = {evidence_guidance, cue_rules (≤ 8), calibration (Platt slot), memory (≤ 5 × 600 characters),
samples}.

The validator rejects:
- identifier-like patterns;
- logit shifts outside [−2, 2];
- rules matching fewer than 2 DEV packets (memorization guard).

Invalid rules are dropped individually and counted. A candidate identical to its parent is
rejected as "no effective change".

## Protocol (bounded, sequential)

1. Run 3 rounds × 2 candidates. The proposer sees DEV feedback and the parent's DEV errors only.
2. Accept a candidate on VAL only if all three hold:
   - mean gain ≥ 0.01;
   - no primary category worse by more than 0.01;
   - m − 0.84·se > 0.
3. The final procedure is frozen. TEST is scored once.
4. A6 reruns the final procedure with memory removed.

## Result (table 20, valid run v3)

| Round | Candidate | Rules dropped | VAL gain (se) | Decision |
|---:|---|---:|---|---|
| 1 | H1.1 | 4 | −0.0000 (0.0000) | REJECTED_NO_GAIN |
| 1 | H1.2 | 3 | +0.0007 (0.0004) | INCONCLUSIVE |
| 2 | H2.1 | 7 | 0.0000 (0.0000) | INCONCLUSIVE |
| 2 | H2.2 | 5 | −0.0000 (0.0000) | REJECTED_NO_GAIN |
| 3 | H3.1 | 7 | 0.0000 (0.0000) | INCONCLUSIVE |
| 3 | H3.2 | 4 | −0.0000 (0.0000) | REJECTED_NO_GAIN |

No candidate was accepted. The final procedure is H0, so A5 = A6 = A3 on every test packet:
- effect Brier 0.255;
- completion Brier 0.406.

## Diagnosis

- The 7B forecaster outputs probabilities at 0 or 1. Cue shifts of ±2 logits therefore do not
  change Brier.
- The proposer never used the calibration slot.
- The proposals are wording cues about specific response phrasing.

## Preserved failed runs

| Run | Defect | Location |
|---|---|---|
| v1 | Proposals truncated at 512 tokens, producing unparsable JSON | `learning_v1_DEFECT_truncated_proposals` |
| v2 | Platt overflow on separable DEV data | `learning_v2_CRASH_platt_overflow` |

Both were fixed before v3. None of these runs used test data.


---

## Update 2026-12-11 — cross-task campaign `crosstask_20261211_v1` (u4)

Refined harness: typed yes/no evidence measurements (exact answer-token scores) + registered ridge-logistic aggregation; validated procedure edits (≤16 questions, ≤5 memory notes, no identifiers, no request-construction or evasion content, no label references). Bounded learning (≤4 rounds × 3 proposals, DEV LOO, gain ≥ .01 and 80% bootstrap lower bound > 0, one VAL confirmation): 6 valid proposals, none accepted (best +.0086), stopped after 2 rounds; A5 = T0, A6 NOT_EVALUABLE. A2 research memory (3 sessions) persisted to a file and re-applied after context reset reproduces forecasts within ≈.001 — persistence of the artifact is real, but no robust benefit. A8 one-time synthesis invalid (17 > 16 questions). Decision H6: NOT_SUPPORTED.
