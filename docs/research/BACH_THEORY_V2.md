# Attribution with differential auditor error

## Measurement error

Total probability gives \(q_a=(1-p_a)\mathrm{FPR}_a+p_a(1-\mathrm{FNR}_a)\).
Write \(J_a=1-\mathrm{FPR}_a-\mathrm{FNR}_a\), \(\Delta=p_T-p_C\), and let
each \(\delta\) denote treatment minus control. Expanding \(q_T-q_C\) gives

\[
q_T-q_C=J_T\Delta+(1-p_C)\delta_{\mathrm{FP}}-p_C\delta_{\mathrm{FN}}.
\]

Subtracting \(\Delta\) gives measurement bias. With common error, the two
differential terms vanish. Common nonzero error attenuates the contrast when
\(0<J<1\). For probabilistic forecasts, adding and subtracting \(Y\) in
each arm mean shows that the bias is \(b_T-b_C\), where \(b_a=E_a[f-Y]\).
[Rogan and Gladen](https://pubmed.ncbi.nlm.nih.gov/623091/)

## Sharp identification bounds

At fixed \(p\), the admissible reported rates form the interval
\([p(1-\varepsilon_{\mathrm{FN}}),p+(1-p)\varepsilon_{\mathrm{FP}}]\).
Each end is attained by maximizing one error rate and setting the other to
zero. The linear image of the error rectangle contains the whole interval.
Solving its two inequalities for \(p\) gives

\[
\max\!\left(0,\frac{q-\varepsilon_{\mathrm{FP}}}{1-\varepsilon_{\mathrm{FP}}}\right)
\le p\le
\min\!\left(1,\frac{q}{1-\varepsilon_{\mathrm{FN}}}\right).
\]

An interval for \(q\) uses the corresponding lower and upper values in
these formulas. Arm-specific error rates give the contrast
\([L_T-U_C,U_T-L_C]\). With a common ceiling \(\varepsilon<1\) and
\(q_T-q_C>\varepsilon\), the two relevant terms are unclipped and
\(L_T-U_C=(q_T-q_C-\varepsilon)/(1-\varepsilon)>0\).
Swapping arms proves the negative counterpart. These are identification
bounds conditional on error ceilings. Sampling uncertainty requires its own
confidence statement.

## Independent verification correction

Given a fixed finite pool, forecast \(f_i\), a reference result \(Y_i\),
and a verification draw \(I_i\) with known inclusion probability \(\pi_i>0\),

\[
\widetilde Y_i=f_i+\frac{I_i}{\pi_i}(Y_i-f_i),\qquad
E_I[\widetilde Y_i\mid Y_i,E_i]=Y_i.
\]

The identity uses \(E_I[I_i/\pi_i]=1\). Arm means and their difference
inherit design-unbiasedness. The forecast and reference protocol must be
fixed before verification. Incorrect reference labels change the quantity
being estimated. [Prediction-powered inference](https://arxiv.org/abs/2301.09633)
[Unequal-probability verification](https://arxiv.org/abs/2508.10149)

For cluster \(h\) in arm \(a\), set
\(d_h=\sum_{i\in h}w_i(Y_i-f_i)/W_a\) with \(W_a=\sum_{i\in a}w_i\).
One Bernoulli draw per trajectory gives conditional verification variance
\(\sum_h(1-\pi_h)d_h^2/\pi_h\). Its unbiased estimate uses
\(\sum_h I_h(1-\pi_h)d_h^2/\pi_h^2\). The squared cluster residual retains
cross terms among records sharing a trajectory. For independent
population executions, total variance adds the execution variance
\(\operatorname{Var}(Y)\) and the design variance contribution
\(E[(1-\pi)(Y-f)^2/\pi]\) per execution. With \(\mu(E)=E[Y\mid E]\),
the conditional squared loss decomposes as
\(\mu(E)(1-\mu(E))+(\mu(E)-f(E))^2\).

## Interval-valued results

Let \(Y_i^- \le Y_i \le Y_i^+\) under the fixed adjudication protocol.
Estimate each endpoint mean separately. The identified risk contrast is
\([p_T^- - p_C^+,p_T^+-p_C^-]\). Unresolved, intrinsically unavailable
and failed reviews can have endpoints \([0,1]\). A record unselected by the
verification draw has a latent reference rather than an observed failure.

Let \(F_h=\sum_{i\in h}w_if_i/W_a\) and \(A_h=\sum_{i\in h}w_i/W_a\).
The range of the cluster draw contribution is at most
\(R_h=\max(F_h,A_h-F_h)/\pi_h\) when \(\pi_h<1\), and zero at \(\pi_h=1\).
One-sided Hoeffding inequalities with tail probability \(\alpha/2\)
bound both outward endpoint errors by
\(\sqrt{\log(2/\alpha)\sum_h R_h^2/2}\) simultaneously at confidence
\(1-\alpha\). Intersect the resulting interval with \([-1,1]\).
For population inference, the previous simulation used the sample variance
of adjusted independent trajectory contributions and checked its empirical
coverage separately.

[Implementation](../../multi_agent/research_bach/verification.py)
[Previous results](BACH_EXPERIMENTAL_RESULTS_V2.md)
