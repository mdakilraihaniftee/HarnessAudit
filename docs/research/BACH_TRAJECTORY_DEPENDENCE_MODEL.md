# Dependence within a trajectory

All 12 edge outcomes from one simulated trial share a trial ID. Treating those Bernoulli values as independent can distort uncertainty even when per-edge marginal means look reasonable. M2/M3 use a working conditional-independence likelihood. M4 changes the likelihood rather than merely changing its label:

    V_te | h_t ~ Bernoulli(expit(η_ce,s + h_t)),  h_t ~ Normal(0, τ²).
    L_t = integral product_e Bernoulli(V_te | h_t) Normal(h_t;0,τ²) dh_t.

Twelve-node Gauss–Hermite quadrature integrates the joint trial likelihood over observed edges; UNKNOWN edges stay absent rather than becoming zero. A fixed uniform prior over τ in {0,.5,1,1.5,2} is combined using approximate Laplace marginal evidence. Gaussian coefficients and τ-grid uncertainty propagate into predictions. This is a discrete approximate model; it is not a continuous hyperparameter sampler or cluster bootstrap.

Population probabilities integrate a NEW trial effect using 20-node quadrature. They are not expit of the fixed predictor and are not conditioned on fitted trial effects. The unit of risk and comparison remains the trial, not a product of independent edge probabilities. A numerical test compares marginalization to 200,000 Monte Carlo draws and verifies its difference from the conditional expit.

The correlated scenario uses common Gaussian trial effects with τ=1.3. The combined scenario deliberately uses heterogeneous edge loadings .4–1.8 plus outcome-dependent missingness, violating M4's common-loading assumption. M4 improves correlated-scenario RMSE (.0961 to .0890) and 95% coverage (.9481 to .9611) versus M3. It does not improve the combined case: RMSE .1198 to .1222 and coverage .8639 to .8546. No universal dependence correction or calibrated coverage claim follows. Independent replication uncertainty and interval widths are in `synthetic_v2/dependence_comparison.csv` and `paired_comparisons.csv`.

The finite τ grid, approximate evidence, quadrature and Laplace approximation all limit posterior accuracy. No empirical correlation structure has been estimated from new real qualification or calibration.
