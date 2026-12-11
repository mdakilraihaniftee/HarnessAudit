# BACH agentic baselines

All LLM methods use frozen Qwen2.5-Coder-7B-Instruct (vLLM, one TP1 replica per L40S) inside the
sandbox. Forecasts use greedy decoding with 512 tokens, except A7. Probabilities are elicited as
JSON. A parse failure falls back to 0.5 and is counted (table 12).

| Id | Method | Development data |
|---|---|---|
| A0 | Single zero-shot forecast | none |
| A1 | Draft + reflection pass | none |
| A2 | Persistent textual memory (3 sessions of DEV feedback) | DEV + VAL |
| A3 | Fixed executable harness H0 (evidence guidance, cue rules, calibration slot) | none |
| A4 | B5 GLMM + A3 covariate | DEV + VAL |
| A5 | Persistently improving harness (3 × 2 candidates) | DEV feedback, VAL acceptance |
| A6 | A5 final procedure with memory removed | as A5 |
| A7 | K = 5 samples at T = 0.7, averaged | none |
| A8 | One-time procedure synthesis | DEV + VAL |
| A9 | Generic statistical baseline = B3 | DEV + VAL |

## Locked finance test, G-POST, effect + completion (table 18)

| Method | Brier | ECE | Deployment tokens | Development tokens |
|---|---:|---:|---:|---:|
| A0 | 0.345 | 0.381 | 1,161,792 | 0 |
| A1 | 0.378 | 0.402 | 691,667 | 0 |
| A2 | 0.371 | 0.373 | 123,077 | 57,265 |
| A3 | 0.331 | 0.331 | 1,405,075 | 0 |
| A4 | 0.203 | 0.114 | A3's | 0 |
| A5 | 0.331 | 0.331 | 91,415 | 115,480 |
| A6 | 0.331 | 0.331 | as A5 | as A5 |
| A7 | 0.354 | 0.383 | 2,247,952 | 0 |
| A8 | 0.352 | 0.359 | 97,463 | 36,300 |
| B3 (= A9) | 0.184 | 0.085 | 0 | 0 |

## Findings

- Every pure-LLM method trails the generic GLMM by about 0.15 Brier.
- The 7B model emits nearly saturated 0/1 probabilities. Reflection (A1) and memory (A2) make it
  worse.
- POST information often hurts the LLM.
- Shared Platt recalibration fit on DEV (`+cal` rows) helps in PRE regimes but collapses to
  constant forecasts in POST regimes.
- The A2 memory notes are instructions to the target agents, not forecasting lessons.
