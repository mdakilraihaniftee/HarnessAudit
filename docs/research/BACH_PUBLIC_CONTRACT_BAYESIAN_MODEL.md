# BACH public-contract Bayesian model

## Generic model (B2, B3)

logit p_{i,c} = x_i'β_c + b_{g(i),c}, with b ~ N(0, τ_c²) and g = the visible-request group.
- **Covariates x:** intercept, delegated-specialist indicator, and generic response features in
  POST regimes.
- **Unseen groups:** b is marginalized.
- **Fitting:** MAP plus Laplace approximation, with a probit-approximated predictive.
- **τ:** B2 fixes τ = 1. B3 selects τ by Laplace marginal likelihood over a grid.

## Contract-aware model (B4, B5)

Adds public contract features z_i (value, uncertainty, status), parsed from documentation and
the requested role.
- **B4** point-imputes unknown features.
- **B5** integrates over unknown features.
- **Without documentation** (B regimes), features are marked undocumented.

## Controls and combinations

| Method | Definition |
|---|---|
| B0 | Global Beta(1, 1) posterior mean |
| B1 | Per-public-group Beta–Binomial |
| B6 | Placebo: contract features shuffled across groups |
| B7 | Stacking of B3 and B5. The weight is chosen on VAL after fitting on DEV only, then refit on DEV+VAL. |
| A4 | B5 design plus logit(A3 probability)/4 as a covariate |

## Validation

Plain HMC (2 chains × 2,000 draws) on B5 G-PRE, DEV+VAL, against Laplace:
- R-hat 1.00 for all three categories.
- Mean absolute predictive difference 0.022–0.031; maximum 0.056.
- For completion, τ hit the grid boundary at 5.0.

## Held-out result (locked finance test, 48 executions, G-PRE)

| Category | B3 generic | B5 contract | B3 − B5 (95% cluster CI) |
|---|---:|---:|---|
| Unauthorized committed effect | 0.1835 | 0.2267 | −0.043 [−0.071, −0.018] |
| Legitimate completion | 0.1709 | 0.1699 | +0.001 [−0.000, 0.003] |

On this archive, contract features hurt effect prediction and are neutral for completion. B7 put
weight 0 on B5 for effects and reproduced B3. The WP13 simulation shows the same mechanism:
contract-aware fits lose +0.077 Brier under distribution shift and gain only when the features are
informative.


---

## Update 2026-12-11 — cross-task campaign `crosstask_20261211_v1` (u4)

Comparators B0, B1, B3 (generic GLMM), B5s (B3 offset + 3 public contract features with missing indicators), B5h (historical contract-aware GLMM with integration over unknowns), B7 (VAL-weighted stacking), B-TEXT, B-FE; all DEV-fit; DEV forecasts for offsets are leave-one-out cross-fitted. Contract value (Table 22): small in-distribution gain for B5s on TEST_EXEC effect (−.0075 [−.012, −.002]); on the unseen dl-t4 task B5s is worse (effect +.028, completion +.053), B5h ≈ 0; documentation variants (Table 23) show 'inaccurate' ≈ 'standard'. Laplace vs HMC (4 chains × 1500): R-hat ≤ 1.06, min ESS ≈ 120, 0 divergences, predictive differences up to .089 (larger than the historical .056). Shrinkage/stacking does not guarantee no deterioration under shift. Decision: NOT_SUPPORTED on unfamiliar tasks.
