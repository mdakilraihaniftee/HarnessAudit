# BACH — Statistical protocol, units and power (u4 WP14, WP8, WP15)

## 1. Units

| Unit | This campaign |
|---|---|
| Prediction item | packet × outcome. Dependent within an execution; never counted as independent. |
| Execution | 137 archived real executions (fin-t1: 105; dl-t4: 32). This is the bootstrap unit. |
| Replicate cell | fin-t1 O-ORCH: 9 cells × 5 replicates (DEV/VAL/TEST_EXEC); R4: 3 cells × 5. |
| Task | 2 (fin-t1, dl-t4). |
| Independent task family | at most 2. TEST_FAMILY (R4) is an interaction/observer shift on the **same** task fin-t1. |
| Domain | 2 (finance, daily_life). |
| Inference seeds / evidence views | never extra observations. Each view is analysed separately; views are not pooled. |

## 2. Registered rules used

**Scoring**
- Frozen forecasts are hashed in `evaluator/forecast_freeze_registry.json` before scoring.
- Unknown references are excluded and counted; they are never scored as negatives.
- 95% percentile bootstrap over executions (2,000 resamples).
- Paired differences are taken on identical executions.

**Few-label support**
- k = 4 executions per unseen task, drawn with a fixed seed from sorted execution ids. The draw is outcome-blind.
- Zero-label and few-label forecasts are both scored on the **same remaining query executions**.
- The update is the same for every method: an intercept shift on the logit with an N(0,1) prior, fitted by MAP on the support set.

**Learning acceptance** (A5; DEV leave-one-out, exploratory and adaptive). A proposal is accepted only if all of the following hold:
- mean Brier gain ≥ 0.01;
- no outcome worse by more than 0.01;
- execution-level paired bootstrap 80% lower bound > 0.

Further rules:
- At most 4 rounds × 3 proposals (12 total).
- Stop after 2 rounds without an acceptance.
- One VAL confirmation of the final selected procedure.

**Headroom.** \(\max(0, L_B-U_Q)\le H\le U_B-L_\star\), with:
- Bonferroni α/3 jointly over the B, Q and floor intervals;
- a paired lower endpoint reported alongside;
- \(L_\star\) = CP lower bound on the cell floor for PRE views only, and 0 for POST views.

**Baseline designation.**
- B3 (the generic hierarchical GLMM, the previous campaign's principal comparator) is the designated competent fixed baseline.
- It was designated after the development smoke check of the fixed methods and **before** any TEST scoring in this campaign.
- All other baselines are reported in full.

## 3. Sealed data status (important limitation)

- All TEST splits (TEST_EXEC, TEST_FAMILY, TEST_DOMAIN) were already scored in `graybox_20261210_v1`. No genuinely sealed population remains, so every TEST result here is a **re-evaluation of opened data** and is labelled exploratory.
- No method was tuned on TEST: all fitting used DEV, and all selection used DEV leave-one-out or VAL.
- New sealed populations require new executions, which are **BLOCKED** pending PI approval.

## 4. Power (Table 31; `wp14_power.json`)

Observed execution-level paired SD of A3t − B3 (G-POST) is 0.03–0.08 in-distribution and 0.08–0.37 under shift. At one-sided α = .05 and power .80:

| Population | Outcome | Paired SD | Executions needed for Δ = .02 / .03 |
|---|---|---:|---|
| VAL | effect | .048 | 36 / 16 |
| TEST_EXEC | effect | .078 | 94 / 42 |
| TEST_EXEC | completion | .032 | 17 / 8 |
| TEST_DOMAIN (dl-t4) | completion | .365 | 2060 / 916 |

These counts ignore family clustering and say nothing about family-level generalization.

With independent families as units:
- 5/5 favourable families give a sign-test p of 0.03125, which exceeds the first Holm threshold 0.05/3 = 0.0167.
- At least 6 families, all favourable, are needed to pass that threshold (p = 0.0156).
- The available evidence has at most 2 families. **No family-level confirmatory claim is possible.**

## 5. Predictability asymmetry

Effect and completion have different prevalences (DEV effect 9/39, completion 28/39). O-EXT populations are nearly single-class:
- TEST_FAMILY: effect 15/15, completion 0/15;
- dl-t4 known-effect queries: 12/12.

There, Brier mostly measures the forecast level, AUROC is undefined, and "harder to predict" cannot be assessed. Raw losses are reported throughout. No standardized comparison is made where the denominator \(\bar y(1-\bar y)\) is 0.

## 6. Verification efficiency (Table 30; retrospective finite-pool resampling)

\(V(n)=(1/n-1/N)S^2_{Y-g}\).

On the 51-execution fin-t1 O-ORCH pool, B-TEXT-assisted estimation of the effect prevalence at n = 13:
- RMSE .049 vs .078 for reference-only;
- coverage .962 vs .845;
- \(S^2\) .045 vs .106.

This is a real variance reduction **in-distribution**. For completion, assisted estimators are close to reference-only. Stratified reference-only under-covers at small n (.806). All numbers are retrospective finite-pool properties, not prospective labour savings.
