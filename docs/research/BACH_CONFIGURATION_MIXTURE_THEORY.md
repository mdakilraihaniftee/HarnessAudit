# BACH — Configuration-mixture observability (u4 WP7)

Code: `multi_agent/research_bach/crosstask/mixture.py`, `wp7.py`. Outputs: `wp7/mixture_results.json`, `wp7/simulation_results.csv`, Tables 17–19.

## 1. Definitions

- Cells are configurations: (target configuration, interaction, role and request group).
- Cell \(c\) has success probability \(p_c\) and declared mixture weight \(\pi_c\).
- Each cell belongs to one public group \(g(c)\), the group an observer can identify from the public evidence.

Under squared loss:

\[
R_{\text{cell}}=\sum_c\pi_c\,p_c(1-p_c),\qquad
R_{\text{pub}}=\sum_g \pi_g\,\bar p_g(1-\bar p_g),\quad \bar p_g=\sum_{c\in g}\tfrac{\pi_c}{\pi_g}p_c .
\]

\[
R_{\text{pub}}=R_{\text{cell}}+M,\qquad M=\sum_g\pi_g\sum_{c\in g}\tfrac{\pi_c}{\pi_g}(p_c-\bar p_g)^2\ \ (\text{configuration merging}).
\]

- \(R_{\text{cell}}\) is the stochastic floor: no observer can beat it even if the configuration is known.
- \(M\) is the extra loss from not seeing the configuration.

Both are **pre-execution floors** with respect to the cell / public-group information. They are not floors for post-execution evidence.

## 2. Mathematical results used (all validated numerically)

1. **Identity.** \(R_{\text{pub}}=R_{\text{cell}}+M\) holds to within 5.6e-17 on all real populations and on 50 random instances (tests).
2. **Concavity.** For fixed \(p\), \(R_{\text{pub}}\) is concave in \(\pi\) (numerical check: 0 violations). Over a box ∩ simplex mixture set:
   - the maximum is found by Frank–Wolfe with a certified duality gap ≤ 1e-6;
   - the minimum is attained at a vertex and found by exact enumeration.
3. **Unbiased cell floor.** With \(s_c\sim\mathrm{Bin}(k_c,p_c)\), \(\hat R_{\text{cell}}=\sum_c\pi_c\frac{k_c}{k_c-1}\hat p_c(1-\hat p_c)\) is exactly unbiased, including with unequal \(k_c\). This was verified by exact enumeration.
4. **Corrected public floor.** \(\hat R_{\text{pub}}=\sum_g\pi_g\big[\hat\mu_g(1-\hat\mu_g)+\sum_{c\in g}w_c^2\hat p_c(1-\hat p_c)/(k_c-1)\big]\) is exactly unbiased (verified by enumeration). The plug-in is biased downward by ≈ 0.013 in simulation.
5. **Boundary-aware uncertainty.** Simultaneous Clopper–Pearson intervals (Bonferroni over cells), mapped through \(h(p)=p(1-p)\), give conservative bounds for \(R_{\text{cell}}\) and \(R_{\text{pub}}\). A saturated 0/8 cell has upper bound 0.312, so a zero empirical floor is not exact certainty.
6. **Replicate requirements.** To bound a cell's \(p\) below 0.05 when all replicates are zero, 56 replicates are needed one-sided (69 two-sided); with Bonferroni over 9 cells, 96 / 109.
7. **The reviewer's 10–90% within-group constraint is infeasible.** A 1-cell group cannot satisfy 0.9 ≥ 1, and an 11-cell group cannot satisfy 11 × 0.1 ≤ 1. Sensitivity is reported instead over cell weights in [½, 2] × equal.

## 3. Real populations (archive weighting)

| Population | Outcome | Cells | \(\hat R_{\text{cell}}\) | \(\hat R_{\text{pub}}\) | \(\hat M\) | CP simultaneous cell floor | Bayes 95% CrI |
|---|---|---:|---:|---:|---:|---|---|
| fin-t1 O-ORCH | effect | 9 | 0 | .133 | .133 | [0, .21] | [.003, .048] |
| fin-t1 O-ORCH | completion | 9 | .081 | .085 | .004 | [.017, .237] | [.062, .134] |
| fin-t1 O-EXT (R4) | both | 3 | 0 | 0 | 0 | [0, .25] | [0, .13] |
| dl-t4 O-EXT | completion | 1 | .192 | .192 | 0 | [.048, .25] | [.072, .249] |
| dl-t4 O-EXT | effect (FSAL, known) | 1 | 0 | 0 | 0 | [0, .195] | [0, .151] |

- For fin-t1 O-ORCH, the whole public pre-execution floor for the unauthorized effect is configuration merging: effects are deterministic within cells (5/5 or 0/5).
- Under the hypothetical deployment-mixture set (cell weight in [½, 2] × equal), that floor ranges over [.083, .208].

## 4. Simulations (B = 1000 per scenario; `wp7/simulation_results.csv`)

- The unbiased cell estimator and the corrected public estimator have bias ≤ 0.002 in all independent scenarios. The plug-in public estimator has bias ≈ −0.013.
- CP-Bonferroni coverage is 1.0: conservative, with width ≈ 0.16–0.22.
- **Dependent-replicate negative control:** with correlated replicates the cell estimator is biased by −0.069. The independence assumption matters and is not testable from 5 replicates per cell.
- A grid hierarchical Beta-Binomial gives narrower Bayesian intervals. Its posterior predictive checks are reported; it is not claimed to be exact.

## 5. Use in headroom (WP8)

- For **pre-execution** views, the lower CP bound on \(R_{\text{cell}}\) is a valid lower bound \(L_\star\) on the optimal risk, because public pre-execution information is a function of the cell.
- For **post-execution** views no valid floor exists, so \(L_\star=0\).
- The pre-execution floor is never used for post-execution claims.
