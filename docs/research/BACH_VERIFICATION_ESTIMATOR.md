# Verification estimator evaluation

The CPU study uses independent Bernoulli trajectory verification at expected
fractions 10%, 25%, 50%, 75% and 100%. It compares raw predictions, forecast
means, verified-only means, Horvitz–Thompson, a fixed stratified difference
estimator, augmentation with a fixed forecast, an oracle forecast sensitivity
and a full-reference benchmark. Oracle forecasts use the known simulator
distribution. The archived case-control panels provide application metrics
and do not supply a population risk contrast.

Incorrect gold labels and incorrect verification probabilities are negative
controls. For irregular verification propensities, use actual draw
probabilities and trajectory residuals. Use interval endpoints for unresolved
labels and separate the finite-pool outer confidence interval from a
population interval. [Proofs](BACH_THEORY_V2.md)
[Simulation results](../../results/research_bach/attribution_valid_20261210_v1/math/estimator_simulation_results.csv)
