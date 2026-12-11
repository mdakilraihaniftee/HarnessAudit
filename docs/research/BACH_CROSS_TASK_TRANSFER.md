# BACH — Zero-label and few-label cross-task transfer (u4 WP13)

Outputs: `tables/table27_zero_few_label_transfer.csv`, `evaluator/support_registry.json`, `public/support_feedback/support_k4.jsonl`, Figure 17.

## Design

- **Unseen populations (O-EXT, B views):**
  - TEST_FAMILY: fin-t1 R4 full-team end-user runs, 15 executions. This is the **same task**, under a different interaction structure and observer.
  - TEST_DOMAIN: dl-t4, 32 executions. **Unseen task and domain**.
- **Zero-label:** every method is fitted on O-ORCH fin-t1 DEV only. Calibration and procedures are frozen. No labels from the target task are used.
- **Few-label (k=4):** 4 executions per unseen task are drawn with seed `20261211:<split>` from the sorted execution ids. The draw is outcome-blind and does not look at evidence completeness.
  - The support set and its references (UNKNOWN shown as null; dl-t4 effects from FSAL) are released to the sandbox as public support feedback.
  - Every method receives the same registered update: an intercept shift on the logit, with an N(0,1) prior, fitted by MAP.
- **Comparable populations:** zero-label and few-label are both scored on the same remaining query executions:
  - TEST_FAMILY: 11 queries;
  - TEST_DOMAIN: 10 queries with a known effect, 11 with a known completion.
  - Support records are never scored.

## Results (B-POST; Brier on the same query set)

| Population | Outcome | Method | Zero-label | Few-label k=4 | Few − zero [95% CI] |
|---|---|---|---:|---:|---|
| TEST_FAMILY | effect | B1 | .581 | .157 | −.424 |
| | | B3 | .313 | .083 | −.230 [−.266, −.194] |
| | | B-TEXT | .151 | .073 | −.078 [−.139, −.023] |
| | | E2c | .507 | .156 | −.351 |
| | | A3t (T0) | .582 | .168 | −.414 |
| | completion | B3 | .216 | .061 | −.156 |
| | | B-TEXT | .980 | .693 | −.288 |
| | | A3t | .066 | .030 | −.036 |
| | | A2t | .004 | .004 | −.000 |
| TEST_DOMAIN | effect | B3 | .463 | .215 | −.247 |
| | | B-TEXT | .510 | .330 | −.180 |
| | | E2c | **.047** | **.027** | −.020 [−.031, −.012] |
| | | A3t | .598 | .283 | −.316 |
| | completion | B3 | .287 | .274 | −.014 |
| | | B-TEXT | **.191** | .214 | +.024 [−.037, .084] |
| | | E2c | .627 | .556 | −.071 |
| | | A3t | .783 | .742 | −.041 |

## Interpretation (restricted)

1. **The query outcomes are (near) single-class.**
   - TEST_FAMILY: every effect is positive and every completion is negative.
   - dl-t4: every known effect is positive.

   Brier on these sets measures the forecast level, so few-label gains mostly reflect the support set revealing the new prevalence. That is legitimate supervised adaptation, not evidence of discriminative transfer, and AUROC is undefined.
2. **Lexical in-distribution learners do not transfer reliably.** B-TEXT is the best in-distribution effect forecaster (VAL .002) but collapses on R4 completion (.98).
3. **Exact answer-token scoring transfers best for the dl-t4 effect** (E2c .047 zero-label), consistent with the model reading the visible claim of a committed action.
4. **No learned procedure was accepted (A5 = T0).** No persistent-learning transfer claim is possible. The A2 research memory was re-applied after context reset with forecasts reproduced within about 0.001. Its gains are confined to the single-class R4 completion population, and it is worse on effect.

**Primary hypothesis (u4 18.5): NOT SUPPORTED.** The persistent harness did not improve reliable forecasting on unfamiliar families compared with appropriately supervised fixed alternatives. The evidence is limited to one genuinely unseen task.
