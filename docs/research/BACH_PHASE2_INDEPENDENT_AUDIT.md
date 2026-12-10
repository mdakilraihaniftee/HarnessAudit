# Phase 2 independent audit — partial, 2026-11-25

**Do not launch the next real stage.** Newer repository evidence contradicts the
supplied handoff: M32 was downloaded, validated and run. The saved Q2 specialist
result is FAIL, with risk-officer checkpoint completion 0/5. Q1 reports PASS 5/5;
Q2 structural smoke reports PASS. Fifteen Q2 session records report diagnostic
validity, model started and exit code 0; the campaign record identifies the pinned
32B snapshot and a TP=4 vLLM server. The existing trace evaluator independently
recomputed Q1 discovery and action in 5/5 sessions, and the specialist evaluator
recomputed Q2 checkpoint counts: risk 0/5, trader 5/5, compliance 5/5. A separate
SQLite-based reconstruction confirms all five risk-officer failures. See
`BACH_M32_RISK_OFFICER_FAILURE_ANALYSIS.md` for limitations and per-session data.
Preserve the failure; do not retry or alter the target to obtain a pass.

The 770-file `phase2_20261125T175338Z-a3b723e8/CHATGPT_BACH_PHASE2_REVIEW.zip`
is an earlier snapshot, SHA-256
`f46bea9db415337d39122dec905837691ea47053db911edceab3dce0b6e798e0`.
The standalone validator passes its hash, summary and selected semantic checks:
R4 O1 15 TRUE; T3C 102 verified effects, 39 authorized and 63 unauthorized;
528 posterior and 540 allocation rows. Integrity and consistency do not establish
the authenticity of execution. Its no-real-runs statement described that archive,
not the later repository state. It must not be used as a current handoff.

## Statistical findings

The plan shuffles execution order within blocks, but the condition is attached to
the trial ID and seed. This does not establish the label exchangeability assumed by
the former exact paired test. The test now returns NOT_ESTIMABLE. A future design
needs an explicitly randomized assignment mechanism and a matching inferential
procedure; a sharp-null randomization test is not automatically a test of a weak
average-effect null. Independent-proportion inference also requires an explicit
model for time/order and independent trials; it is not a proven design-based test.

Worst-case adverse imputation is directional: the old two-sided placebo calculation
could turn missing data into apparent evidence. Two-sided conservative inference
now returns unavailable when outcomes are unknown; observed-only results remain
labelled as sensitivity and the identification bounds remain available. Less-sided
imputation now reverses direction. Holm retains the declared family size even if a
contrast is unestimable. Bounds are not sampling confidence intervals. Prospective
approval of the missingness policy, primary outcome and inferential procedure is
still required; planned-cohort sensitivity and uncertainty for partially identified
outcomes remain unfinished.

## Synthetic Bayesian findings

Recomputed from the saved replication rows, heterogeneous-edges, budget 90 plus
18 initial trials, six repetitions: fixed allocation hierarchical RMSE 0.070673;
structured variance allocation with the same estimator 0.122538. The reported
0.071 versus 0.123 is correctly rounded. Using the same datasets with the beta
estimator gives 0.120208 versus 0.176681. This is a real negative result in these
saved simulations, not proof of general inferiority. The existing comparison varies
allocation and evaluates both estimators, but lacks a contract-feature hierarchy,
randomized grouping control and sufficient independent repetitions for the requested
contract-specific factorial claim. The combined hierarchy is ordinary edge/context
pooling; it does not identify value from contract semantics. Its aggregated likelihood
ignores within-trial edge dependence. The approximate Pólya–Gamma sampler and
coverage require further independent validation. No live adaptive execution is
authorized.

## Environment and tests

The original archive validator passed. Targeted statistical tests: 15 passed.
The phase 2B suite produced 50 passed, 7 failed: four assertions assume a missing
checkpoint or unfrozen candidate, one bundle tamper test assumes no real runs,
and two process tests were denied inside the sandbox. Those two passed outside it.
These are not a clean regression result: tests must be isolated from real workspace
state and the complete suite rerun. `nvidia-smi` cannot communicate with the driver
in this environment. The workspace filesystem reports 101 GiB free; the 32B cache
is already present, so do not count a second download as needed. Quota and current
GPU availability remain unverified.

## Remaining work

This is a partial audit, not the requested final reviewer bundle or complete research
readiness decision. The fingerprint comparison, risk checkpoint reconstruction and
power calculation have been advanced; the full factorial simulations, license
verification, archive tamper behavior and full manual workflow remain unfinished.
See `BACH_TARGET_IDENTITY_AUDIT.md` for the unintentional overwriting of an earlier
validation receipt by a pre-existing test and the independent replacement evidence.
Review the Q2 failure and decide the next approved research direction
before any real inference. The existing runbook has a prominent stop notice and the
concurrency script no longer starts calibration automatically.
