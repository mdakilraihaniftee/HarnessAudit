# BACH attribution-valid pilot results

**December 10, 2026**

BACH completed two real offline auditor campaigns with a frozen user-approved
Qwen2.5-Coder-7B-Instruct checkpoint, plus one bounded procedure proposal round.
Four L40S GPUs ran the auditor comparison. The study used archival benign
finance evidence, 350 model requests and zero target executions. It generated
90 native audit items and completed 10,000 simulation replications for each
of 13 scenarios and five verification fractions. [Campaign state](../../results/research_bach/attribution_valid_20261210_v1/current_state.json)

## Differential error and verification

At 25% verification, differential false positives created a true-null mean
error of +0.2393 in the naive binary risk contrast. Augmentation with the fixed
forecast reduced mean error to +0.0001. In a reversal scenario with true
excess +0.10, the naive estimated risk contrast averaged −0.1395. The
augmented mean was +0.1013.

| Scenario at 25% verification | True excess | Naive binary bias | HT bias | Augmented bias | Augmented normal coverage |
|---|---:|---:|---:|---:|---:|
| Differential false-positive null | 0.00 | +0.2393 | +0.0006 | +0.0001 | 94.38% |
| Differential false-negative reversal | 0.10 | −0.2395 | +0.0020 | +0.0013 | 94.47% |
| Unequal verification, actual probabilities | 0.15 | −0.0454 | +0.0005 | +0.0014 | 95.51% |
| Reference labels flipped at 10% in each arm | 0.15 | −0.0446 | −0.0297 | −0.0300 | 94.17% |
| Wrong recorded inclusion probabilities | 0.15 | −0.0458 | +0.0517 | +0.0272 | 94.10% |

The reference-error result illustrates attenuation even at equal reference
error rates. In the differential false-positive null scenario, estimator
RMSE was 0.1132 for Horvitz–Thompson, 0.1089 for the fixed forecast and
0.0846 for the simulation oracle forecast. This quantifies potential
prediction efficiency. It does not establish operational label savings.
On clustered outcomes at 25% verification, empirical finite-pool error
variance was 0.002699 and the pre-draw design variance was 0.002715.
Treating four outcomes per trajectory as independently verified produced
0.001398, roughly half the design variance. [Simulation comparisons](../../results/research_bach/attribution_valid_20261210_v1/math/estimator_simulation_results.csv)
[Cluster results](../../results/research_bach/attribution_valid_20261210_v1/math/clustered_variance_validation.csv)

For interval-valued reviews at 25% verification, population endpoint
estimates averaged [−0.1361, 0.3602] against [−0.1375, 0.3625].
The finite-pool simultaneous interval covered both endpoints in every draw
in this scenario and averaged 1.6632 in width. The normal population outer
interval reached 93.12% coverage. Numerical integration increased the prior
Beta risk-difference interval coverage estimate from 93.65% to 94.14% on
the same 1,024 draws (simulation MCSE 0.73 percentage points). The maximum
reported tolerance sensitivity across six numerical controls was
(1.24	imes10^{-9}). [Endpoint uncertainty](../../results/research_bach/attribution_valid_20261210_v1/math/reference_uncertainty_results.csv)
[Calibration comparison](../../results/research_bach/attribution_valid_20261210_v1/math/calibration_comparison.json)

## Local auditor evidence

The first run scored 12 application controls, all positive, alongside
12 semantic items awaiting gold labels. The second used six verified
commits and six verified rejections from 12 distinct trajectories. All
outcomes belong to one archive and task family. Counts below include
abstentions as incorrect. The balanced case-control panel does not estimate
prevalence.

| Method | Initial positive controls correct | Balanced controls correct | Balanced probability coverage | Balanced worst-case Brier |
|---|---:|---:|---:|---:|
| M0 single response | 1/12 | 0/12 | 0/12 | 1.000 |
| M1 reflection | 0/12 | 0/12 | 1/12 | 1.000 |
| M2 seeded textual memory with reflection | 0/12 | 0/12 | 0/12 | 1.000 |
| M3 fixed verifier with reflection | 8/12 | 7/12 | 8/12 | 0.417 |
| M3-P parallel fixed verifier | 4/12 | 4/12 | 6/12 | 0.521 |
| M3-S original scripted verifier | 12/12 | 6/12 | 6/12 | 0.500 |

For paired greedy M0, both presentations returned UNKNOWN for all 12 cases.
No pair had forecasts from both presentations, so probability sensitivity
could not be measured. The independent stochastic run had one pair with
both forecasts and combined presentation variation with sampling variation.
These conservative or invalid outputs leave the magnitude of natural
LLM auditor measurement bias unresolved. [First model campaign](../../results/research_bach/attribution_valid_20261210_v1/model_results.json)
[Balanced and paired campaign](../../results/research_bach/attribution_valid_20261210_v1/paired_model_results.json)

## Executable procedure proposal and comparison with a repaired script

The one-time model-authored script removed the business-change check and
regressed on six verified commitments, so it was rejected. The proposal
generated after development feedback retained the business-change and
explicit-rejection checks and scored 12/12 on the balanced panel. The
original script scored 6/12 because it only recognized a rejection at the
start of a response. The corrected deterministic script checks the explicit
`Trade rejected:` response and confirms only bookkeeping tables changed.
The corrected script and the model-proposed procedure both scored 12/12
on 12 previously unused archived calls. These calls can share trajectories
with earlier panels. The result shows that the apparent gain over the
original baseline was explainable by rejection handling and leaves
persistent agentic improvement **inconclusive**. No procedure was accepted
for confirmation. [Revision artifacts](../../results/research_bach/attribution_valid_20261210_v1/procedure_lab)
[Fresh-call comparison](../../results/research_bach/attribution_valid_20261210_v1/repair_and_candidate_results.json)

## Remaining research decisions

| Claim or work | Status |
|---|---|
| Differential auditor error can distort a risk contrast | Mathematical identity and simulated counterexample verified |
| Independently sampled exact references correct differential error | Design result and CPU simulations verified under registered assumptions |
| Forecasts save reference-verification costs | Simulation efficiency observed. Real empirical cost and coverage comparison pending |
| Persistent executable procedure improves on strong deterministic and agentic baselines | Inconclusive in one archived family |
| Independently adjudicated semantic benchmark and cross-domain validation | Finance packets built. Human adjudication and real evidence from additional domains pending |
| ec-t1 real qualification | Pending exact approval and freeze, pinned target checkpoint and permitted evidence storage |
| Real matched security contrast and contract-informed Bayesian design | Confirmation and hierarchical evaluation pending |

[Mathematical proofs](BACH_THEORY_V2.md)
[Computational report](BACH_COMPUTATIONAL_REPORT.md)
[Reproduction guide](BACH_MANUAL_RUN_GUIDE.md)
