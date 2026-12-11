# Variance-aware verification

## Independent Bernoulli design

Let \(m_i\) be a reference forecast and \(d_i=f_i-m_i\). A coefficient
fitted independently of the inference verification draws gives
\(g_i=m_i+\lambda d_i\). The generalized difference estimator replaces
\(f_i\) by \(g_i\) in the previous correction. The same conditional
expectation gives design-unbiasedness. Under independent Bernoulli draws,
the verification variance is proportional to

\[
R(\lambda)=E[w(Y-m-\lambda d)^2],
\qquad w=\frac{1-\pi}{\pi}.
\]

Writing \(A=E[wd^2]\) and \(B=E[wd(Y-m)]\) yields
\(R(\lambda)=R(0)-2B\lambda+A\lambda^2\). At \(A>0\), complete the square
to obtain \(\lambda^\star=B/A\). Projection onto a closed interval gives
the constrained minimizer. At \(A=0\), \(wd=0\) almost surely, so every
coefficient has the same objective. The implementation returns zero.
If zero is admissible, the oracle minimizer cannot have greater risk than
the reference. Independently estimated coefficients preserve point
validity under the design. Their realized efficiency depends on
calibration size and shift. Ridge replaces \(A\) by \(A+\gamma\).
[PPI++](https://arxiv.org/abs/2311.01453)

With cluster sampling, aggregate the weighted residual within each
trajectory before squaring it. The same quadratic applies to cluster
residuals and cluster differences with weights \((1-\pi_h)/\pi_h\).
Substituting itemwise squared losses would discard the covariance terms.

## Fixed-size verification

Under simple random sampling without replacement of \(n\) of \(N\)
trajectories, \(E[\overline{Y-g}_S]=\overline{Y-g}_N\). Consequently
\(\bar g_N+\overline{Y-g}_S\) is design-unbiased and its variance is

\[
\operatorname{Var}_S(\bar g_N+\overline{Y-g}_S)
=\frac{1-n/N}{n}S^2_{Y-g}.
\]

Expanding this centered sample variance gives the oracle coefficient
\(\operatorname{Cov}(d,Y-m)/\operatorname{Var}(d)\). Zero forecast
variation makes the choice irrelevant. A constant \(g\) cancels and
recovers the reference-only sample mean. Under stratified independent
sampling, weight each stratum estimate by its population share and each
variance by the square of that share. This variance is distinct from the
one for independent Bernoulli draws.

For a conservative selection rule, fit the candidate on development data
and use disjoint pairs of independent calibration units to estimate the
difference in residual variances. Half the expected squared residual
difference within an i.i.d. pair equals the residual variance.
For bounded forecasts each paired gain is bounded in \([-2,2]\).
A one-sided Hoeffding bound with a Bonferroni allocation across
comparisons yields a lower bound for the gain in that calibration
population. Accept augmentation only when the bound clears the specified
gain. Transport to a shifted population still requires assumptions.
The empirical guard in this campaign selected the reference configuration
at the registered validation budget.

## Boundary and unresolved-reference intervals

For population binary outcomes with i.i.d. executions and unstratified
sampling independent of outcomes, invert binomial tails in each arm.
Construct an outer difference interval by subtracting the opposite
endpoints using Bonferroni protection. A finite pool with fixed-size
verification has hypergeometric rather than binomial counts. Invert
both hypergeometric tails over the integer number of positives and apply
the same contrast arithmetic. At census size the finite-pool interval
collapses. Population uncertainty remains.

For unresolved outcomes, bound \(p_T^- - p_C^+\) from below and
\(p_T^+ - p_C^-\) from above. Each uses two one-sided bounds.
Allocating \(\alpha/4\) to each tail yields a simultaneous outer interval
for the two endpoints. The exact count construction applies to binary
endpoint indicators with simple random sampling. It is not used for
unequal weights, dependent item draws, or fractional group means.
The campaign reports the exact hypergeometric construction beside a
Hoeffding bound for bounded fixed-size residual means and studentized
intervals where the design admits a variance estimate.
[Clopper–Pearson](https://academic.oup.com/biomet/article-abstract/26/4/404/291538)
[Exact hypergeometric intervals](https://www.tandfonline.com/doi/full/10.1080/01621459.2014.966191)

[Implementation](../../multi_agent/research_bach/variance_aware.py)
[Design validation](../../tests/test_bach_variance_aware.py)
