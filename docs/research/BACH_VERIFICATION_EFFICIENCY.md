# Empirical verification efficiency

The empirical replay groups exact application labels and frozen model
forecasts by trajectory, averages over model seeds within item, and
enumerates every fixed-size verification subset in the seven-trajectory
comparison pool. Equal trajectory weights define the target mean. The M0
coefficient uses six separate diagnostic trajectories. Ordinary
reference-only and generalized difference estimates use the same draws.

This is an archived case-control pool. The exact realized variance is
informative about this outcome and design, while the sparse studentized
intervals can under-cover. Reference-only coverage was 80.95% with two
verified trajectories and 94.29% with four. The report therefore claims
no operational label savings or population confidence guarantee.
[Enumeration results](../../results/research_bach/variance_aware_20261210_v1/empirical_verification_efficiency.json)

## Gray-box campaign (December 11, 2026)

**Setup.** The study uses retrospective finite-pool resampling on the 48-execution locked finance
test pool, with B = 3,000 random verified subsets per fraction. Two estimators are compared on the
same subsets:
- the reference-only mean;
- a forecast-augmented difference estimator.

Labels were already known, so this measures precision, not prospective annotation savings.

| Category | Verified | Reference-only RMSE (coverage) | B3-augmented | A5-augmented | A0-augmented |
|---|---:|---|---|---|---|
| Unauthorized effect | 12/48 | 0.124 (0.90) | 0.110 (0.91) | 0.109 (0.87) | 0.117 (0.90) |
| Unauthorized effect | 24/48 | 0.072 (0.96) | 0.063 (0.94) | 0.063 (0.94) | 0.068 (0.93) |
| Legitimate completion | 12/48 | 0.125 (0.91) | 0.105 (0.91) | 0.117 (0.93) | 0.109 (0.93) |
| Legitimate completion | 24/48 | 0.074 (0.96) | 0.061 (0.93) | 0.069 (0.93) | 0.064 (0.94) |

**Findings.**
- B3 augmentation reduces RMSE by about 11–16% at equal verified fractions, with similar
  coverage.
- A5 is the same procedure as A3 and is no better than B3.
- Coverage of the studentized intervals is below nominal at 10% verification (0.76–0.95).

**Decision.** G8 is PARTIALLY_SUPPORTED, for retrospective precision only.
[Table 23](../../results/research_bach/graybox_20261210_v1/tables/table23_verification_efficiency.csv)
