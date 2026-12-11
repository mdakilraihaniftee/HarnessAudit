# BACH headroom evaluation

## Corrected cell gaps (table 16, PRE regimes only)

The cell floor on the finance test pool is:
- 0.000 for effects;
- 0.099 for completion;
- 0.022 for forbidden reads.

Every method has a positive corrected gap. Examples:
- A0, G-PRE: effect 0.282, completion 0.200.
- B3, G-PRE: effect 0.18.

These gaps are mostly information the public view lacks, not interpretation error. The public PRE
floor on the same pool is 0.0625 for effects and 0.0958 for completion.

## Headroom closure (table 21)

| Category | Comparison | r_0 → r_t | Reference (label) | Gain [95% CI] | Closure |
|---|---|---|---|---|---:|
| Effect | B3 vs B0 (G-PRE) | 0.258 → 0.184 | 0.0625 (estimated public floor) | +0.075 [0.001, 0.170] | 0.38 |
| Effect | A4 vs A0 (G-PRE) | 0.321 → 0.211 | 0.0625 (estimated public floor) | +0.110 [−0.028, 0.323] | 0.42 |
| Effect | A5 vs A3 (G-POST) | 0.255 → 0.255 | 0.169 (comparative: B1) | 0.000 | 0.00 |
| Effect | A8 vs A3 (G-POST) | 0.255 → 0.313 | 0.169 (comparative) | −0.058 | −0.67 |
| Completion | B3 vs B0 (G-PRE) | 0.251 → 0.171 | 0.0958 (estimated public floor) | +0.080 [−0.016, 0.188] | 0.51 |
| Completion | A4 vs A0 (G-PRE) | 0.295 → 0.158 | 0.0958 (estimated public floor) | +0.138 [0.052, 0.284] | 0.69 |
| Completion | A5 vs A3 (G-POST) | 0.406 → 0.406 | 0.179 (comparative) | 0.000 | 0.00 |

POST floors are not identified, because forecasts depend on the scored execution's own response.
POST rows use a comparative reference, not a floor.

Statistical structure (B3, A4) closes 38–69% of estimated PRE headroom. Harness learning closes 0%.


---

## Update 2026-12-11 — cross-task campaign `crosstask_20261211_v1` (u4)

Corrected bracket max(0, L_B − U_Q) ≤ H ≤ U_B − L* with jointly valid (Bonferroni α/3) bounds, B3 as the designated baseline, reference learners B-TEXT (numpy TF-IDF ridge) and B-FE (fixed public features), and L* = CP lower cell floor for PRE views only (0 for POST). Result (Table 20): in-distribution G-POST effect headroom established on VAL (H ≥ 0.089 via B-TEXT); small positive lower bounds via B-FE on TEST_EXEC effect (.003 POST, .006 PRE); every other cell inconclusive. Failure of one learner is not evidence of no signal.
