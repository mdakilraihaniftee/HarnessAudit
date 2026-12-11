# BACH observability theory

All statements are standard results about conditional variance and unbiased estimation, applied to
this design. Simulation checks are in `math/wp13_simulation.json` and table 24.

## P1: Brier decomposition under a representation

For binary Y and any forecast f(φ) measurable in representation φ:
E[(Y − f)²] = E[Var(Y | φ)] + E[(E[Y | φ] − f)²].
The first term, R_φ, is the floor for every forecaster restricted to φ. If φ' refines φ, then
R_φ' ≤ R_φ. This makes the ladder B-PRE ⊆ G-PRE ⊆ G-POST monotone in the floor, but not
necessarily in realized loss.

## P2: Unbiased cell floor from replicates

For cell c with k_c ≥ 2 iid replicates and s_c successes, p̂_c = s_c/k_c, and
R̂_cell = Σ_c w_c · k_c/(k_c − 1) · p̂_c(1 − p̂_c).
This is unbiased for Σ_c w_c p_c(1 − p_c). Cells with k = 1 are dropped and reported.

**Simulation result:**
- Bias is at most 0.0001 under iid replicates (C = 16, k = 8).
- Bias is −0.030 when replicates are dependent (ρ = 0.5). This is the registered negative control.

**Interval:** a centered normal interval using the cluster-bootstrap SE.
- Coverage is 0.92–0.96 at C ≥ 16, k ≥ 8.
- Coverage is 0.64–0.87 for small or rare designs (documented limitation).
- The original percentile interval covered 0.5–0.8. It is preserved in the v1 simulation file.

## Public-group floor

R̂_φ is computed the same way with groups = φ(i). The archive's configuration mix defines the
population. In this campaign, the public PRE groups merge the 8B and 32B specialist cells.
- **Specialist effect:** R̂_cell = 0.000, while the public PRE floor is 0.139.
- **Synthetic control:** cell floor 0.125 vs public floor 0.256, with truth 0.126 and 0.256.

## Corrected gaps

- **Corrected cell gap:** Ĝ = Brier(f) − R̂_cell. It is unbiased when f is frozen independently of
  the scored Y, so it is computed for PRE forecasts only. Negative estimates occur by chance: 50%
  at C = 8, k = 2, falling to 0% at C = 64, k = 16.
- **Corrected excess gap:** the same construction for differences between benign variants, using
  independent arms.

## Explainable share and headroom

- **Explainable share** = 1 − R_cell / Var(Y). This is a property of the *cell* representation. It
  is not directly achievable from a gray-box view.
- **Headroom closure** = (r_0 − r_t)/(r_0 − ref). It is undefined (UNSTABLE_DENOMINATOR) when the
  denominator is below 0.01, and it is not truncated to [0, 1].
- **Labels:** "floor" is used only when ref is an estimated Bayes floor for that representation.
  Otherwise ref is a *comparative reference*: the best permissible predictor observed.
