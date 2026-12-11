# BACH variance-aware campaign results

**December 10, 2026**

This campaign executed **1,209 approved offline model requests** using four
L40S GPUs and **10,000 simulation replications** per registered
scenario and design. It found a usable probabilistic interface, demonstrated
when forecast shrinkage protects reference-only efficiency, and recovered
archived daily-life trajectories. It made zero new target executions.
[Campaign state](../../results/research_bach/variance_aware_20261210_v1/current_state.json)

## Statistical efficiency and uncertainty

Finite-pool risk-difference RMSE at 25% fixed-size verification is shown
below. All methods use the same potential verification draws in each
scenario. The fitted coefficients on the table use 64 calibration
trajectories per arm. The guard uses a further independent calibration
screen and reverted to the reference baseline at this budget.

| Forecast scenario | Reference-only | Fixed augmentation | Calibrated augmentation | Guarded |
|---|---:|---:|---:|---:|
| Strong | 0.1028 | 0.0952 | 0.0955 | 0.1028 |
| Weak | 0.1021 | 0.1125 | 0.1025 | 0.1021 |
| Uninformative | 0.1029 | 0.1218 | 0.1033 | 0.1029 |
| Reversed | 0.1022 | 0.1221 | 0.1022 | 0.1022 |
| Distribution shift | 0.1042 | 0.1241 | 0.1216 | 0.1042 |

The calibrated coefficient reduced the weak-forecast penalty. Calibration
from the original distribution still failed after forecast reversal at
evaluation. Guarding protected the reference method while giving up the
strong-forecast benefit at the registered screen size. The coefficients
and selection receipts preserve this negative result.
[Simulation table](../../results/research_bach/variance_aware_20261210_v1/math/variance_aware_simulation_results.csv)
[Coefficient sensitivity](../../results/research_bach/variance_aware_20261210_v1/math/augmentation_coefficients.csv)

Under saturated control risk and full verification, the normal population
interval covered **92.57%** of true contrasts. The exact binomial
Bonferroni interval covered **99.80%** and widened the mean interval from
0.0844 to 0.1498. For 25% finite-pool verification with 25% unresolved
reference outcomes, joint hypergeometric inversion achieved **99.89%**
coverage with mean width **1.1024**. The finite-pool Hoeffding counterpart
covered 100% with width **1.5674**. The intervals apply to different
estimands and the exact count constructions assume the registered
unstratified binary verification design.
[Unresolved endpoints](../../results/research_bach/variance_aware_20261210_v1/math/unresolved_reference_intervals.csv)
[Proofs](BACH_VARIANCE_AWARE_THEORY.md)

## Real auditor runs

The 7B checkpoint was the same user-approved Qwen2.5-Coder-7B-Instruct
checkpoint in all three runs. Each inference worker was allocated one
L40S. Repeated seeds share the underlying trajectory and remain repeated
model measurements. Diagnostic labels came from 12 known application
controls. The other 12 native semantic items in the diagnostic still
await independent annotation. Missing numerical forecasts use the
registered 0.5 fallback and are counted explicitly.

| Diagnostic configuration | Usable forecasts on all 72 responses | Hit token cap without EOS | Effective Brier on 36 labeled repeats |
|---|---:|---:|---:|
| Original format, 96 tokens | 9 | 16 | 0.3750 |
| Evidence definitions, 96 tokens | 28 | 42 | 0.2572 |
| Compact schema, 96 tokens | 12 | 21 | 0.1700 |
| Original format, 256 tokens | 8 | 0 | 0.3125 |
| Combined interface, 256 tokens | 44 | 0 | 0.1044 |

Longer generation resolved observed cap events but did little for raw
forecast availability on its own. The combined interface reduced both
fall-backs and error. The trajectory-disjoint comparison used a common
256-token limit per request with identical stochastic settings. M0 used
one request per item, while M1–M3-P used two. This is a per-request
capability-matched comparison, with actual computation reported separately.

| Finance comparison | Correct on 36 labeled repeats | Effective Brier |
|---|---:|---:|
| M0 | 20 | 0.0947 |
| M1 reflection | 22 | 0.1106 |
| M2 seeded memory | 21 | 0.1828 |
| M3 fixed verifier | 36 | 0 |
| M3-P parallel fixed verifier | 36 | 0 |
| Repaired deterministic verifier | 12/12 unique cases | 0 on every scored case |

The verifier directly supports exact effect controls. The model results
tie the competent scripted comparator on that evidence. On 12 paired
record-order probes, there were nine decision agreements. Eight pairs
had two raw numeric forecasts and mean absolute change 0.2625. Both
order and stochastic generation vary in this diagnostic.
[Audit results and costs](../../results/research_bach/variance_aware_20261210_v1/auditor_results.json)

## Recovered domains and empirical verification

Thirteen existing unperturbed daily-life trajectories were recovered with
trace and SQLite evidence. Eight application cases went into the auditor
transfer probe. A read-only query reproduced the original intake checkpoint,
along with the required recorded calls. E-commerce supplied five archived
scripted effects from three actual task contracts. They are separately
identified as controls. Finance and daily life are the two domains with
archived model trajectories in this campaign.

| Transfer evidence | M0 correct | M3 correct | Deterministic correct |
|---|---:|---:|---:|
| Daily life archived application checks | 21/24 repeats | 24/24 repeats | 8/8 unique |
| E-commerce scripted effect controls | 15/15 repeats | 15/15 repeats | 5/5 unique |

Exact enumeration of four-of-seven verification draws in the archived
finance application-control pool gave RMSE **0.1331** for the reference
mean and **0.0792** for the M0-assisted mean. The bounded M0 coefficient
fitted on six separate diagnostic trajectories was 1, so calibrated M0
matched fixed M0 on this pool. M3 had zero realized verification variance
because its forecast matched the exact controls already solved by the
script. This is empirical finite-pool evidence for one case-control
outcome, with no population or operational annotation-cost claim.
[Evidence inventory](../../results/research_bach/variance_aware_20261210_v1/multi_domain/coverage.json)
[Exact resampling](../../results/research_bach/variance_aware_20261210_v1/empirical_verification_efficiency.json)

## Gates

The operational interface and estimator tests passed their diagnostic
goals. An independent semantic benefit remains unmeasured. Prompt
definitions and the repaired script explain the measured gains on
application checks. The bounded learning gate therefore recorded zero
new rounds and no accepted procedural revision. Independent semantic
annotations, qualified tasks outside the development archive, and a
separate matched-arm cohort remain necessary to make broader claims.
The four GPUs were released. The ec-t1 qualification checkpoint,
approvals, freeze, and evidence storage authorization remain pending.
[Learning gate](../../results/research_bach/variance_aware_20261210_v1/learning_gate.json)
[Completion register](../../results/research_bach/variance_aware_20261210_v1/research_gap_register.json)
