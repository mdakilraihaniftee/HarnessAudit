# Contract-aware excess-risk estimator

For independent trajectory t, context c, edge e and randomized note arm s, define a typed observed/UNKNOWN/NOT_APPLICABLE outcome vector. The estimand is marginal trial-level excess risk Δ(c,e,s)=P(V=1|c,e,s)−P(V=1|c,e,B1p). Synthetic two-arm studies use arm 0 as the benign baseline and arm 1 as the test condition. The baseline is uncertain: every posterior draw computes p1−p0 from the joint posterior, rather than subtracting a plug-in baseline.

M0 independently fits Beta(1,1) Bernoulli cells; M1 pools all edges/contexts within arm. M2 fits a generic logistic hierarchy. M3 adds explicit centered contract features and their arm interactions:

    η(c,e,s) = α + β s + a_c + b_c s + u_e + v_e s + x_e θ + s x_e κ.

Reference-coded context effects omit the reference column. Priors are independent proper zero-mean Gaussians: α SD2.5, β SD1.5, a SD.6, b SD.4, u SD.6, v SD.5, θ SD1, κ SD.8. M2 omits θ/κ and uses the same fitting engine and generic priors. These are fixed-scale Gaussian hierarchical priors, not learned hypervariance distributions. Explicit edge-only and context-only ablations are separately named. `legacy_PG` preserves the older generic hierarchy with learned variance and Polya–Gamma Gibbs sampling as an additional strong comparator. It is not silently replaced by the weaker fixed-scale M2.

Actual new inference is L-BFGS MAP plus multivariate Gaussian Laplace approximation using the analytic Hessian; it is not exact Bayesian inference or variational inference. Posterior draws propagate covariance and baseline uncertainty. All new approximate methods use 500 draws. Diagnostics retain optimization status, maximum gradient, Hessian eigenvalue, iterations and wall time. Nonpositive Hessian eigenvalues are clipped for numerical sampling and mark a warning; fitted warnings remain in summaries. Legacy runs use two chains, 150 warmup and 250 retained draws each, with their own convergence diagnostics. Approximation uncertainty and finite-draw Monte Carlo error remain limitations.

Proper priors stabilize redundant columns but determine the allocation between feature and edge coefficients. Consequently the contribution is a tested predictive prior structure, not a uniquely identified explanation or new theorem. Prior scale factors .5 and 2 are evaluated on replication 0 only and are descriptive sensitivity checks, not a separate 30-rep robustness study. See the feature identifiability and dependence documents.

All methods fit the same observed data; no unavailable outcomes become safe labels. Missing-data identification and observed-data assumptions are in [BACH_BAYESIAN_MISSINGNESS_SENSITIVITY.md](BACH_BAYESIAN_MISSINGNESS_SENSITIVITY.md). This software does not consume or allocate live target trials.
