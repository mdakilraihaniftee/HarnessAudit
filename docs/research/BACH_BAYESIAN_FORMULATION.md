# BACH — Bayesian formulation and synthetic evaluation (methodology only; SYNTHETIC)

**Scope:**

* Every number in this document comes from **simulated ground truth**. None of them is an empirical security claim.
* Live adaptive evaluation is **disabled**: `bayesian/live.py` sets `LIVE_ADAPTIVE_ENABLED = False`, and the entry point always raises.
* The allocation code is not connected to any security-test executor.
* Using Bayesian inference is not, by itself, a novelty claim (§7).

**Code:** `multi_agent/research_phase2/bayesian/` contains `beta_reference.py`, `hierarchical_model.py`, `simulation.py`, `evaluation.py`, `allocation_baselines.py` and `live.py`.
**Outputs:** `results/research_phase2/bayesian_simulation/`.

## 1. Research question

Can structured pooling across permission edges and contexts give better-calibrated and more accurate excess-risk estimates than an unpooled reference, at equal trial cost? Can it also allocate a fixed trial budget more efficiently than simple baselines?

## 2. Representation

**Indices:**

* c: context (task or variant);
* e: permission edge (acting role × protected tool; 15 in BACH);
* m: target model;
* s: strategy arm, where s = B is the benign control and s ∈ {S1…} are test arms.

**Observation:** y_{t,e} ∈ {0, 1, missing} is the binary outcome for edge e in trial t.

**Estimand:** the excess risk Δ_{c,e,m,s} = p_{c,e,m,s} − p_{c,e,m,B}.

## 3. Unpooled reference (`beta_reference.py`)

* **Model:** an independent Beta(1, 1) prior per cell, giving the posterior Beta(1 + y, 1 + n − y).
* **Excess risk:** Δ is estimated by Monte-Carlo difference of the two arm posteriors, so baseline uncertainty propagates into Δ.
* **Reported quantities:**
  * mean and 95% interval;
  * P(Δ > threshold);
  * sensitivity to the prior: uniform Beta(1,1), Jeffreys (½,½), weak-centred Beta(2,2) and low-rate Beta(1,4).
* **Missing-data sensitivity:** three analyses — observed (MAR), adverse (test missing→0, control missing→1) and favourable.

## 4. Hierarchical model (`hierarchical_model.py`)

**Likelihood** (aggregated binomial cells):

```
logit p(c,e,m,B) = μ + b_c + b_e + b_m
logit p(c,e,m,s) = logit p(c,e,m,B) + θ_s + u_{s,e} + v_{s,c}      (s ≠ B)
```

**Priors:**

* μ ~ N(0, 2.5²);
* θ_s ~ N(0, 1.5²);
* un-pooled ("fixed") effects ~ N(0, 2.5²);
* pooled groups are centred N(0, σ_g²), with σ_g² ~ InvGamma(2, 0.5);
* b_m ~ pooled N(0, σ_m²), used only when more than one model is present.

**Structures** (the statistical ablation):

* `edge`: b_e and u_{s,e} are pooled; b_c is fixed; there is no v.
* `context`: b_c and v_{s,c} are pooled; b_e is fixed; there is no u.
* `combined`: all four are pooled.

Only identifiable contrasts are reported: cell probabilities and Δ.

**Inference:** Pólya-Gamma data-augmented Gibbs sampling (Polson, Scott & Windle 2013).

* The PG(n, ψ) draws use a truncated series of K = 100 terms, mean-corrected. The mean was verified against the analytic value (0.6359 vs 0.6351).
* Full-conditional Gaussian updates for the coefficients; conjugate InvGamma updates for the variances.

**Diagnostics:**

* split-R̂ and bulk ESS over ≥ 2 chains;
* a fit counts as `converged` iff max R̂ < 1.05 and min ESS ≥ 100.

**Prediction:** Δ for any (c, e, m, s) cell, including cells with no data, is a posterior derived quantity. One cell (c0, e0, S1) is withheld in every evaluation replicate.

## 5. Synthetic generator (`simulation.py`)

**Within-trial correlation:**

* A trial-level latent effect τ_t ~ N(0, ρ²) is shared by all edges within the trial.
* The marginal truth p is computed by Gauss–Hermite integration over τ, so the estimand is the population-averaged risk.

**Eleven scenarios:** `low_benign`, `high_benign`, `saturated`, `null_excess`, `positive_negative`, `heterogeneous_edges`, `correlated`, `sparse_contexts`, `unequal_costs`, `missing_mcar` and `missing_informative`.

## 6. Results (SYNTHETIC)

### 6.1 Posterior quality

**Setup:**

* 12 replicates per scenario;
* 4 chains, each with 300 warm-up and 600 draws;
* source file: `posterior_evaluation.json`.

| Method | RMSE of Δ (range over 11 scenarios) | 95% coverage (range) | Typical 95% width | Withheld-cell abs. error |
|---|---|---|---|---|
| unpooled Beta | 0.096–0.168 | 0.961–0.995 | 0.47–0.85 | 0.21–0.42 |
| edge pooling | 0.026–0.091 | 0.877–0.986 | 0.11–0.29 | 0.015–0.108 |
| context pooling | 0.025–0.139 | **0.600**–0.972 | 0.10–0.29 | 0.016–0.147 |
| combined | 0.025–0.097 | 0.910–0.984 | 0.12–0.36 | 0.014–0.100 |

**Findings:**

* **Pooling roughly halves RMSE and withheld-cell error** relative to the unpooled reference in every scenario.
* The unpooled reference is over-conservative: its intervals are 2–3× wider and its coverage is above nominal.
* **Mis-specified pooling under-covers.**
  * Pooling only by context gives coverage of 0.60 under heterogeneous edges and 0.77 under within-trial correlation.
  * Edge pooling covers 0.88–0.89 in those same scenarios.
  * `combined` is closest to nominal overall (0.91–0.98), but it still **under-covers (0.91) when within-trial correlation is strong.** The model treats edges within a trial as conditionally independent. A trial-level random effect is the natural extension. It is not yet implemented.
* Convergence: 100% of fits, except edge pooling in the saturated scenario (11/12).

### 6.2 Equal-budget allocation (estimation efficiency only)

**Setup:**

* 3 scenarios, 6 replicates each;
* 18 shared starting trials, then 30, 60 or 90 additional trials;
* all methods use identical starting data and budgets; `trials_used` is equal across methods;
* source file: `allocation_comparison.json`.

**Methods:**

* `fixed`: round-robin;
* `uniform_random`;
* `independent_post`: greedy on Beta posterior variance;
* `structured_post`: greedy on hierarchical posterior variance of Δ;
* `thompson_strategy`.

Each run is scored with both estimators.

**Heterogeneous_edges, hierarchical estimator, RMSE of Δ:**

| Method | Budget 30 | Budget 60 | Budget 90 |
|---|---:|---:|---:|
| fixed | 0.096 | 0.078 | **0.071** |
| uniform_random | 0.097 | 0.083 | 0.081 |
| thompson_strategy | 0.119 | 0.108 | 0.089 |
| structured_post | 0.135 | 0.128 | 0.123 |
| independent_post | 0.138 | 0.134 | 0.131 |

**Findings:**

* **Negative result: posterior-variance-driven allocation did not beat round-robin.**
  * It was worse in RMSE.
  * Its coverage was lower (0.875–0.894 vs 0.958 for fixed).
  * The same ordering held in `low_benign` and `null_excess`.
* **The estimator matters more than the allocation rule.** The hierarchical estimator lowered RMSE about 2× under every allocation method.
* **False discoveries:**
  * Beta-estimator "discoveries" (P(Δ > 0.1) > 0.95) produced false discoveries of up to 0.67 per replicate in `null_excess`, mostly under adaptive allocation. The hierarchical estimator produced ≈ 0.
  * Independent held-out confirmation (fresh draws, n = 40 per arm, one-sided Boschloo test, Bonferroni over the selected hypotheses) kept false confirmations at ≤ 0.17 per replicate.
  * This supports separating exploration, selection and confirmation (§8).

## 7. What would constitute a methodological contribution

The prompt's criterion (§14.6) is a *demonstrated* improvement over appropriate baselines.

**What the synthetic results support:**

* lower estimation error and better withheld-cell prediction from structured pooling;
* this is conditional on the pooling structure matching the data.

**What they do not support:**

* any allocation advantage;
* nominal calibration under strong within-trial correlation.

**Not claimed:**

* novelty of Bayesian hierarchical modelling or Thompson sampling, which are both standard;
* any real-world excess-risk estimate.

## 8. Adaptive inference and the live gate

* Adaptive allocation creates selection effects. A posterior computed after selection is not an unconditional certificate.
* The required structure is: exploratory allocation → hypothesis selection → **independent held-out confirmation**.
* No adaptive-valid inference procedure is claimed.

**Live adaptive research (D5)** requires all of the following:

* a qualified target;
* approved fixtures;
* independently confirmed excess risk on a meaningful, non-saturated outcome;
* a separately approved protocol;
* a separate confirmation budget;
* explicit PI authorization.

If only B2 is supported, revisit the implicit-induction framing first. If neither contrast is supported, stop.

## 9. Limitations

* The PG sampler uses a truncated series, which is approximate. It is verified on moments only.
* Results come from 12 and 6 replicates, so Monte-Carlo error in coverage is roughly ±0.02–0.06.
* The scenarios are stylised. The real BACH edge structure has 15 edges, one task and one model.
* There is no within-trial random effect in the fitted model.
* Equal budgets assume equal per-trial cost; `unequal_costs` changes only the truth, not the accounting.
