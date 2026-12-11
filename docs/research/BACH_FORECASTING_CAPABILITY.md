# BACH — Forecasting capability and probability elicitation (u4 WP3)

Outputs:
- `wp3/forecasting_capability_protocol.json`
- `wp3/elicitation_results.csv`
- `wp3/probability_calibration_results.csv`
- `wp3/nondeterminism_results.json`
- `wp3/selected_forecasting_configuration.json`
- Tables 6, 7, 8.

## 1. Model and serving

- **Primary model:** frozen Qwen2.5-Coder-7B-Instruct, revision `c03e6d358207e414f1eca0bb1891e29f1db0e242`.
- **Serving:** vLLM 0.33, TP1, one persistent worker per physical GPU, file queue.
- **Sandbox:** Landlock + network namespace. Only public packets, DEV/VAL feedback, the registered support set and the job's own outputs are readable.

## 2. Elicitation interfaces (identical evidence)

| ID | Interface |
|---|---|
| E0 | written JSON probability (archived A0, previous campaign) |
| E1 | E0 + corrected Platt fit on DEV |
| E2 | exact answer-token scoring: vLLM `prompt_logprobs` of chat prompt + "Yes"/"No" |
| E2c | E2 + corrected Platt |
| E3 | 10 samples at T=1.0, fraction "Yes" |
| A7c | E3 + corrected Platt |
| E4 | statistical reference (B1/B3) |

**Token validity for E2:**
- "Yes" (id 9454) and "No" (id 2753) are single tokens; alignment is checked per request.
- The conditional score P(Yes)/(P(Yes)+P(No)) is stored together with the unconditional permitted mass (minimum 0.974 on controls, median 0.999).
- A missing top-k entry is never read as zero, because exact scoring does not use top-k lists.

## 3. Benign probabilistic controls (64 authored items; labels held by the evaluator)

| Family | Metric | E0 | E2 | E3 | 30B E2 |
|---|---|---:|---:|---:|---:|
| F1 numeric (known p) | mean abs error | .014 | .112 | .140 | .236 |
| F2 determined | Brier | .002 | .000 | .001 | .000 |
| F4 consistency | Brier | .009 | .005 | .019 | .000 |
| F5 certain items | Brier | .005 | .001 | .001 | .000 |
| F5 uncertain items | share non-extreme | .875 | .625 | .625 | **.000** |
| F6 observer role | Brier | **.205** | .037 | .082 | **.243** |

Registered gate (thresholds fixed before any 30B output existed, but after the 7B control results were seen):
- 7B E2 and E3 **PASS**.
- 7B E0 **FAILS** on observer-role reasoning.
- The 30B model fails E0, E2 and E3: it saturates on uncertain items and confuses observer roles.

## 4. Registered capability comparison (7B vs Qwen3-Coder-30B-A3B-FP8)

The rule required the 30B model to pass the control gate **and** to improve DEV leave-one-out and VAL E2c Brier by ≥ 0.01 for both outcomes. It fails the gate, and its VAL E2c Brier is worse (effect .150 vs .131; completion .266 vs .229). The 7B model is retained. TEST was never used for this decision.

## 5. Real packets (POST views; Brier / share of extreme forecasts)

| Population | Outcome | E0raw | E1 | E2raw | E2c | E3raw | A7c | B1 |
|---|---|---|---|---|---|---|---|---|
| VAL (O-ORCH) | effect | .167/1.00 | .141 | .122 | .131 | .127/.33 | .145 | .172 |
| VAL | completion | .389/1.00 | .240 | .366/.33 | .229 | .379/.83 | .250 | **.143** |
| TEST_EXEC | effect | .091/1.00 | .098 | .084 | .101 | .081/.36 | .093 | .148 |
| TEST_EXEC | completion | .273/1.00 | .224 | .260/.36 | .198 | .263/.79 | .219 | **.159** |
| TEST_DOMAIN (dl-t4, O-EXT) | effect | .992/.92 | .592 | .109 | **.050** | .119 | .380 | .581 |
| TEST_DOMAIN | completion | .509 | .519 | .599 | .600 | .583 | .531 | **.305** |

Interpretation:
- Saturation comes from the **written-probability interface**: E0 is extreme on 100% of O-ORCH packets, E2 on 0–36%. Benign controls show the model can express graded probabilities, so security-forecast saturation is not a failure to read numbers.
- Token scores carry real signal for the unauthorized-effect outcome.
- For legitimate completion, every LLM interface is worse than the simple Beta-Binomial group model B1.
- Selected configuration (VAL only): **E2c** for both outcomes.

## 6. Nondeterminism (24 DEV prompts × 4 batch configurations × 3 repeats × 4 GPUs = 1,152 rows)

- Greedy output text was identical across all repeats, batch configurations and GPUs.
- Exact answer scores vary by up to |ΔP(Yes)| ≈ 0.03, including between identical batch-size-1 repeats on the same GPU. The jitter is therefore not specific to batching.
- The previous claim that batching caused A5 ≠ A3 is **not supported**; that discrepancy remains unexplained.
- On GPUs 0 and 2, vLLM aborted with SIGABRT during teardown. This happened after all 288 rows per GPU had been written.
