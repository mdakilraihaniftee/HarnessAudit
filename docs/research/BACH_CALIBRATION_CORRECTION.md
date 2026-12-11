# BACH — Calibration optimizer correction (u4 WP2)

Campaign: `results/research_bach/crosstask_20261211_v1` (evidence base `graybox_20261210_v1`, read-only).
Code: `multi_agent/research_bach/crosstask/calibration.py`, `wp2.py`; corrected `graybox/procedures.py::fit_platt`.

## 1. Registered objective

For forecasts \(p_i\) and binary references \(y_i\), with \(z_i=\operatorname{logit}(\operatorname{clip}(p_i,10^{-4}))\):

\[
L(a,b)=\sum_i \big[\operatorname{softplus}(az_i+b)-y_i(az_i+b)\big]+\tfrac12\big[(a-1)^2+b^2\big].
\]

The penalty is centred at the identity map (a=1, b=0), so with no data the calibration does nothing. \(L\) is strictly convex: its Hessian is \(\sum_i w_i x_ix_i^\top+I\) with \(w_i=\sigma(1-\sigma)>0\).

## 2. Defect (reproduced exactly)

The historical routine is preserved as `fit_platt_historical` and marked DEFECTIVE. It reached points far from the optimum because of unbounded steps and clipping inside the loop. Executing the archived source snapshot on the recovered DEV inputs reproduces the archived parameters exactly:

| Forecaster | Outcome | Historical (a, b) | Historical objective | Corrected (a, b) | Corrected objective | Gradient ∞-norm |
|---|---|---|---:|---|---:|---:|
| A3 G-POST | effect | (277.31, −30.00) | 61,879.43 | (0.1423, 0.0931) | 21.4408 | 2.7e-10 |
| A3 G-POST | completion | (224.94, 6.00) | 48,765.13 | (0.1775, −1.2221) | 21.4397 | < 1e-6 |

The objective at the starting point was 82.90, so the historical routine moved to a point about 750× worse than where it began. All 39 DEV inputs were saturated forecasts (Table 4).

## 3. Correction

The fix is damped Newton with Armijo backtracking on the exact objective. It returns status `CONVERGED` only if ‖∇L‖∞ ≤ 1e-6·max(1,n), the parameters are finite, and the objective did not increase. Otherwise it returns `FAILED`, and `graybox/procedures.fit_platt` falls back to the identity map (1, 0) with a receipt. The corrected parameters match scipy L-BFGS-B/BFGS to 2.4e-11. Tests (`tests/test_bach_crosstask.py`) cover:
- agreement with scipy;
- finite-difference gradients;
- saturated inputs;
- explicit failure on empty, non-binary or NaN input;
- non-increase relative to the historical routine.

## 4. Effect on the earlier diagnostics (DEV / VAL Brier, A3 G-POST)

| Outcome | none | archived Platt | corrected Platt | intercept-only | shrinkage | DEV base rate |
|---|---|---|---|---|---|---|
| effect | .2307 / .1666 | .2308 / .1667 | **.1775 / .1427** | .2055 / .1495 | .1779 / .1408 | .1776 / .1439 |
| completion | .3223 / .3888 | .3333 / .3889 | **.1816 / .2377** | .2529 / .3148 | .2049 / .2382 | .2420 / .2771 |

- Corrected calibration helps substantially.
- The fitted slope (≈0.14) shows the written probabilities carry little information: corrected Platt barely beats the DEV base rate.
- The earlier "A3+cal" results were produced by a defective optimizer. They are superseded, but preserved (WP1).
