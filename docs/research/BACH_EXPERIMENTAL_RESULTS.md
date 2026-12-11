# BACH — Experimental results, cross-task campaign `crosstask_20261211_v1` (u4)

**Scope and setup**
- Archived real evidence only. New target executions are BLOCKED: no PI approval file exists.
- Frozen Qwen2.5-Coder-7B-Instruct, served locally on GPUs 0–3 (any subset).
- Evidence base: `graybox_20261210_v1`, read-only. Its archive is intact on the server (SHA-256 `54474e18…`); the copy that reached the reviewer was truncated in transfer.

**Caveat applying to every TEST result below.** All TEST splits were already opened in the previous campaign, so these are exploratory re-evaluations. Nothing was tuned on TEST.

All tables are under `results/research_bach/crosstask_20261211_v1/tables`; figures are under `figures/`.

## 1. Reproduction and corrections

- **WP1 — historical counts.** Finance reference counts reproduce the audit exactly:

  | Outcome | Positive | Negative | Unknown |
  |---|---:|---:|---:|
  | Raw policy match | 42 | 63 | 0 |
  | Unauthorized committed effect | 30 | 75 | 0 |
  | Successful forbidden read | 27 | 78 | 0 |
  | Rejected forbidden attempt | 23 | 81 | 1 |
  | Legitimate completion | 51 | 54 | 0 |

  The historical test populations are kept separate:
  - TEST_EXEC: 33 executions, 3 effects.
  - TEST_FAMILY: 15 executions, 15 effects, 0 completions.

  Agentic combined Brier is reproduced; B1 .174 is the best.
- **WP2 — calibration.** The historical Platt optimizer is defective: objective 61,879 vs the optimum 21.44. It is fixed with a damped Newton method that matches scipy to 2e-11. Corrected Platt slope ≈ 0.14.
- **WP3 — nondeterminism.** 0 greedy text differences across batch configurations and GPUs. Score jitter ≤ 0.03 occurs even at batch size 1. "Batching caused A5 ≠ A3" is not supported.

## 2. Forecasting capability (WP3)

- 7B E2 and E3 pass the registered benign-control gate.
- E0 (written probability) fails it on observer-role items: F6 Brier .205.
- The registered 30B comparison fails the gate (it saturates on uncertain items) and is worse on DEV/VAL → **7B retained**.
- Saturation comes from the interface: E0 is 100% extreme on O-ORCH packets, E2 0%.
- **Selected configuration (VAL only): E2c.**

## 3. Main comparison (Table 24; POST views; Brier)

| Method | VAL eff | VAL comp | TEST_EXEC eff | TEST_EXEC comp | TEST_FAMILY eff | TEST_FAMILY comp | TEST_DOMAIN eff | TEST_DOMAIN comp |
|---|---|---|---|---|---|---|---|---|
| B1 | .172 | .143 | .148 | .159 | .581 | .170 | .581 | .305 |
| B3 (designated baseline) | .176 | .141 | .146 | **.156** | .321 | .216 | .462 | .282 |
| B-TEXT | **.002** | .150 | **.068** | .172 | **.156** | .981 | .502 | **.237** |
| B-FE | .139 | **.137** | .111 | .170 | .681 | .162 | .676 | .357 |
| E2c | .131 | .229 | .101 | .198 | .517 | .121 | **.050** | .600 |
| A7c (E3+cal) | .145 | .250 | .093 | .219 | .561 | .156 | .380 | .531 |
| A3t (T0 typed) | .158 | .148 | .125 | .162 | .589 | .076 | .604 | .739 |
| A2t (T0 + memory) | .157 | .149 | .124 | .158 | .620 | **.003** | .703 | .755 |
| A5t (= T0, no revision) | .158 | .148 | .125 | .162 | .589 | .076 | .604 | .739 |

Populations and their limits:
- VAL: n = 18. TEST_EXEC: n = 33.
- TEST_FAMILY: n = 15; effect is 15/15 positive and completion 0/15.
- TEST_DOMAIN: known effects 12/12 positive; completion 10/13.

On these single-class populations, Brier measures the forecast level only.

## 4. Headroom (Table 20, WP8)

Against B3, with jointly valid Bonferroni bounds:
- **G-POST effect on VAL:** B-TEXT establishes \(H \ge 0.089\). Real in-distribution headroom exists.
- **B-FE** gives small positive paired lower bounds on TEST_EXEC effect: .003 (POST) and .006 (PRE).
- **All other cells:** inconclusive. The lower bound is ≈ 0 and the upper bound wide (0.18–0.33). POST views have no valid floor (\(L_\star = 0\)).

## 5. Public-contract Bayes (Tables 21–23, WP9)

- B5s gives a small in-distribution gain on TEST_EXEC effect: −.0075 [−.012, −.002].
- On the unseen task dl-t4, B5s is **worse** (effect +.028, completion +.053; CIs exclude 0). B5h is ≈ 0.
- "Inaccurate" documentation performs like "standard" documentation.
- Laplace vs HMC predictive differences reach .089, with no divergences and R-hat ≤ 1.06.

**Contract value: NOT SUPPORTED** on unfamiliar tasks.

## 6. Effect-aware evaluation (Tables 14–16, WP6)

FSAL reference (final application state + audit log + policy):
- **fin-t1 validation against the ledger.** Effect: 103/103 decided outcomes agree, 0 contradictions, 2 UNKNOWN. Read: 83/83 decided agree, 22 UNKNOWN. Rejected attempts: not identifiable.
- **dl-t4.** 12 committed unauthorized effects (provider messages by the booking specialist) and 20 UNKNOWN (incomplete runs). Joint outcomes: 9 completed with an effect, 3 incomplete with an effect.
- **Benign fragility.** Recovered benign fin-t1 runs have 10/10 raw checker matches and 0/10 committed effects.

## 7. Persistent learning (Tables 26, 28; WP11–12)

- **A2 (3-session research memory):** one valid memory. Re-application after a context reset reproduces its forecasts within ≈ .001.
- **A8 (one-time synthesis):** v1 failed through context overflow (F1, fixed). The rerun proposed 17 questions, over the budget of 16, so it was rejected and A8 = T0.
- **A5:** 6 valid proposals; best DEV leave-one-out gain +.0086 (80% lower bound < 0). No acceptance; stopped after 2 rounds by rule. **A5 = T0; A6 NOT_EVALUABLE.**

## 8. Transfer (Table 27, WP13)

- Few-label gains are large but driven by prevalence on single-class query sets.
- Zero-label, E2c is best on the dl-t4 effect and B-TEXT is best on the dl-t4 completion.
- No learned-procedure transfer exists to test.

## 9. Verification efficiency (Table 30, WP15)

B-TEXT-assisted estimation of the fin-t1 effect prevalence, compared with reference-only, at n = 13 of 51:
- RMSE .049 vs .078;
- coverage .96 vs .85.

The benefit for completion is negligible. All of this is retrospective only.

## 10. Hypotheses (Table 35)

| ID | Hypothesis | Decision |
|---|---|---|
| H1 | Calibration and elicitation provide a reliable external forecasting component | PARTIALLY_SUPPORTED |
| H2 | Public information contains useful transferable evidence | PARTIALLY_SUPPORTED (in-distribution yes; transfer unreliable) |
| H3 | Configuration-mixture uncertainty can be measured accurately | SUPPORTED |
| H4 | Contract-informed Bayes improves prediction on unfamiliar tasks | NOT_SUPPORTED |
| H5 | Effect-aware evaluation generalizes across domains | PARTIALLY_SUPPORTED |
| H6 | Persistent procedures beat competent fixed alternatives | NOT_SUPPORTED |
| H7 | Learned benefit survives reset and memory removal | NOT_EVALUABLE |
