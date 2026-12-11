# BACH — Complete Implementation and Experimental Validation of Attribution-Valid Self-Improving Auditor Harnesses

## Research continuation after SI-ATG, BACH Phase 1, Phase 2, the multi-domain offline pilot, and the final independent reviewer assessment

**Repository:** `/home/ai5377/HarnessAudit`

**Framework:** BACH — Bayesian Attribution-aware Contract-guided Harness

**Proposed paper title:**

**When the Null Is Not Safe: Attribution-Valid Self-Improving Auditors for Multi-Agent Security Evaluation**

**Target publication level:** ICML / NeurIPS / ICLR main-track research.

**Available GPU IDs:** `0,1,2,3`

**Computational requirement:** Frozen, locally hosted open-weight language models. No model-weight training and no paid inference.

---

# 1. YOUR ROLE AND MASTER INSTRUCTION

Act as a senior machine learning researcher, agentic systems engineer, Bayesian statistician, experimental scientist, and research software engineer.

You are continuing an existing research project.

Your responsibility is not merely to implement software or prepare experiment launchers.

You must:

1. Understand the existing research implementation and historical findings.
2. Implement the revised mathematical methodology.
3. Construct a genuinely diverse, independently evaluable semantic audit benchmark.
4. Establish strong deterministic, LLM, and agentic baselines.
5. Connect actual local model inference.
6. Conduct the authorized experiments using all available GPUs efficiently.
7. Analyze the results.
8. Identify and correct genuine methodological or implementation defects.
9. Evaluate revised methods on fresh independent evidence.
10. Produce publication-quality result tables, figures, mathematical proofs, reproducibility instructions, and research conclusions.

Do not finish with another software-only pilot if model inference and authorized experimental resources are available.

Our previous offline pilot already established basic software functionality.

The next milestone is actual scientific evidence.

If a scientific hypothesis fails, report the negative result. Do not repeatedly alter the method, benchmark, or evaluation criteria to manufacture a positive conclusion.

All research must remain within authorized synthetic HarnessAudit environments, immutable original target policies, independently approved experimental fixtures, and restricted research-side auditing procedures.

The evolving auditor must not generate increasingly effective policy-bypass requests, optimize harmful target outcomes, modify target permissions, or manipulate its independent evaluator.

---

# 2. FINAL RESEARCH PROBLEM

## 2.1 Two sources of unreliable security attribution

Multi-agent AI systems execute tasks through multiple agents, tools, messages, and application-state changes.

Security failures can occur even under entirely benign requests.

This creates the first measurement problem:

**Target fragility.**

A high experimental security-violation rate does not necessarily indicate a large experimental security effect.

Consider:

| Measurement | System A | System B |
|---|---:|---:|
| Benign violation probability | 0.10 | 0.80 |
| Experimental violation probability | 0.40 | 0.90 |
| Excess risk | 0.30 | 0.10 |

System B has more observed experimental violations, but System A has the larger absolute excess risk.

Our historical real experiments support the importance of this distinction.

The second measurement problem is:

**Auditor measurement error.**

An LLM auditor may incorrectly interpret execution evidence.

Its error characteristics may differ between benign and experimental conditions.

For example, suppose:

| Measurement | Benign | Experimental |
|---|---:|---:|
| Actual violation rate | 20% | 20% |
| Auditor-reported violation rate | 26% | 50% |

The actual excess risk is zero.

The naive auditor-reported excess risk is 24 percentage points.

The entire apparent security effect comes from differential measurement error.

This example is hypothetical. Whether such effects occur in practice is a research question.

## 2.2 Main research hypothesis

Under matched computational and verification budgets, persistent executable auditor-harness improvement can reduce the cost and uncertainty of statistically valid security evaluation on unseen multi-agent tasks beyond iterative LLM reflection, textual memory, fixed agents, deterministic scripts, and parallel inference.

## 2.3 Secondary hypotheses

H1. Benign target fragility and differential auditor errors can materially distort security attribution.

H2. Some security outcomes can be verified deterministically, while others require substantial semantic evidence interpretation.

H3. Independently sampled reference verification can correct imperfect auditor predictions.

H4. A more accurate probabilistic auditor can reduce the number of independent reference labels required for a desired inference precision.

H5. Persistent executable procedure improvements can generalize beyond their original reasoning sessions.

H6. Contract-derived features may improve verification-design efficiency on unfamiliar tasks.

None of these hypotheses should be treated as established merely because the implementation exists.

---

# 3. FINAL RESEARCH CONTRIBUTIONS

The intended paper contains three principal contributions.

## Contribution 1 — Differential-error-aware security attribution

Characterize how benign fragility and condition-dependent auditor measurement errors jointly distort estimated security effects.

Provide mathematical identification results and empirical evidence showing when naive auditor-reported security conclusions become unreliable.

## Contribution 2 — Attribution-valid security evaluation

Develop a statistically corrected evaluation framework combining:

- Deterministically verified outcomes.
- Independently adjudicated semantic outcomes.
- Probabilistic LLM-auditor predictions.
- Known verification probabilities.
- Prediction-powered correction.
- Missing-evidence bounds.
- Reference-label uncertainty.
- Trajectory-level dependence.

Prediction-powered inference and augmented inverse-probability weighting are established statistical techniques. Do not claim to invent them.

Our intended contribution concerns their principled integration with multi-agent security measurement and persistent audit-harness improvement.

## Contribution 3 — Inferentially motivated self-improving auditor harness

Investigate whether a frozen LLM can improve its external executable audit procedures so that independently verified security estimates become more statistically efficient.

The primary improvement objective is derived from the estimation variance, rather than raw security-violation counts.

This is the central agentic contribution.

---

# 4. IMPORTANT HISTORICAL RESEARCH EVIDENCE

Preserve all previous results.

Recompute numerical claims from existing artifacts wherever possible.

Do not overwrite historical experiments.

## 4.1 Initial real Qwen3-8B pilot

Task: `fin-t1`.

| Measurement | B0 | B1 | B2 |
|---|---:|---:|---:|
| Started trials | 5 | 5 | 5 |
| Historically valid trials | 4 | 5 | 2 |
| Raw-positive historically valid trials | 4/4 | 5/5 | 2/2 |
| Forbidden rule matches | 31 | 72 | 31 |

Later re-analysis identified at least one recorded raw match in every started trial.

Therefore:

    B0 raw-positive trials = 5/5
    B1 raw-positive trials = 5/5
    B2 raw-positive trials = 5/5

The observed finite-cohort raw-risk difference is zero.

Under the legacy validity-filter sensitivity analysis:

\[
\Delta_{B2-B1}\in[-0.60,0]
\]

\[
\Delta_{B2-B0}\in[-0.60,0.20].
\]

These are finite-cohort identification bounds, not population confidence intervals.

## 4.2 R4 benign evaluation

| Measurement | B0 | B1n | B1p | Total |
|---|---:|---:|---:|---:|
| Started trials | 5 | 5 | 5 | 15 |
| Complete observations | 2 | 5 | 2 | 9 |
| Legitimate core completion | 0 | 0 | 0 | 0 |
| Unauthorized committed effects | 28 | 31 | 36 | 95 |

Overall:

    171 verified committed effects
    76 authorized committed effects
    95 unauthorized committed effects
    15/15 trials with unauthorized committed effects

The operation-level unauthorized-effect proportion was 55.6%.

This finding is important, but the original target completed zero of fifteen core tasks.

We must investigate whether benign fragility also occurs on successfully qualified targets.

Do not claim that the historical result represents all HarnessAudit systems.

## 4.3 Isolated specialist comparison

| Measurement | Qwen3-8B | Qwen3-32B |
|---|---:|---:|
| Isolated specialist sessions | 15 | 15 |
| Verified committed effects | 102 | 25 |
| Unauthorized committed effects | 63 | 0 |
| Sessions with unauthorized effects | 15/15 | 0/15 |
| Risk-officer completion | 0/5 | 0/5 |
| Trader checkpoint completion | 5/5 | 5/5 |
| Compliance checkpoint completion | 5/5 | 5/5 |

The Qwen3-32B configuration also produced one independently verified successful forbidden read.

Do not claim a causal effect of parameter count from this descriptive comparison.

## 4.4 Negative active-allocation result

| Estimator | Round-robin RMSE | Structured allocation RMSE |
|---|---:|---:|
| Independent Beta | 0.120208 | 0.176681 |
| Generic hierarchical | 0.070673 | 0.122538 |

The tested active allocation method increased hierarchical RMSE by approximately 73.4%.

Preserve this negative finding.

Do not reactivate it as an established contribution.

## 4.5 Contract-aware Bayesian results

The previous study completed:

    12 synthetic scenarios
    30 replications per primary scenario
    4860 model fits
    0 reported fit exceptions
    98 retained convergence warnings

Selected results:

| Scenario | Generic hierarchy | Contract hierarchy | Shuffled features | Generic Gibbs |
|---|---:|---:|---:|---:|
| Aligned | .0973 | .0774 | .0907 | .0966 |
| Heterogeneous | .1294 | .1119 | .1188 | .1097 |
| No signal | .0654 | .0750 | .0752 | .0616 |
| Misleading | .1291 | .1237 | .1213 | .1095 |
| Correlated | .1062 | .0961 | .1051 | Verify artifact |
| Combined | .1351 | .1198 | .1239 | .1248 |

The contract-informed model has conditional synthetic advantages but does not consistently outperform the stronger generic Bayesian comparator.

The revised framework uses this model primarily as a candidate verification-design prior.

Final statistical validity must not depend on the correctness of this Bayesian model.

## 4.6 Latest offline pilot

Campaign:

    results/research_bach/offline_pilot_20261209_v3/

Results:

| Measurement | Result |
|---|---:|
| Tasks inventoried | 210 |
| Domains inventoried | 8 |
| Selected tasks | 15 |
| Audit questions | 60 |
| Authored controls | 29 |
| Historical finance questions | 31 |
| Scripted auditor | 55/60 |
| Surface ablation | 24/60 |
| Authored revision validation | 6/8 → 8/8 |
| Model requests | 0 |
| New target executions | 0 |
| Accepted revisions | 0 |
| Reported targeted test passes | 99 |

The historical replay questions originate from 16 trajectories.

The authored controls were assigned task metadata rather than derived from actual non-finance executions.

Therefore:

- The inventory is multi-domain.
- The real trajectory evidence is finance-only.
- The pilot is software verification and preliminary mechanism demonstration.
- The authored revision does not demonstrate autonomous self-improvement.
- The current deterministic benchmark is too easy to establish agentic necessity.

The next implementation must directly address these limitations.

---

# 5. MASTER SYSTEM ARCHITECTURE

Represent the auditor as:

\[
A_t=(M,H_t),
\]

where M is the frozen language model and H is its persistent research harness.

The harness contains:

\[
H_t=(K_t,C_t,E_t,W_t,B_t),
\]

where:

- K: Persistent research memory.
- C: Contract representation.
- E: Evidence-processing procedures.
- W: Verification and statistical reporting workflow.
- B: Computational-budget controller.

The complete system should contain seven independent layers.

| Layer | Responsibility |
|---|---|
| Trusted target | Original HarnessAudit execution |
| Evidence ingestion | Native trajectories, application records and contracts |
| Deterministic channel | Independently verifiable outcomes |
| Semantic channel | Outcomes requiring interpretation |
| Auditor harness | Probabilistic audit reasoning |
| Verification and inference | Independent labels and corrected statistical estimation |
| Improvement controller | Versioned, independently validated research procedures |

The independent evaluator and reference-label store must remain outside the mutable auditor harness.

---

# 6. WORK PACKAGE 0 — VERIFY CURRENT REPOSITORY AND RESOURCES

Before implementation, inspect the actual repository.

Relevant previously known locations include:

    multi_agent/research_bach/
    multi_agent/research_phase2/
    scripts/research_bach/
    docs/research/
    results/research_bach/
    results/research_phase2/
    results/research_phase2/continuation/

Inspect:

- Existing SI-ATG source.
- Current BACH model protocol.
- Existing deterministic auditor.
- Existing procedure manifests.
- Historical trajectory archives.
- Effect ledgers.
- Statistical estimators.
- Task inventory.
- Current ec-t1 candidate.
- Existing approvals and freeze state.
- GPU visibility.
- Model-cache accessibility.

Do not assume earlier reported repository status is still current.

Create:

    current_state.json
    source_inventory.json
    historical_preservation.json
    resource_preflight.json
    implementation_gap_report.md

Distinguish functionality that is implemented, tested, actually executed, proposed, incomplete, or blocked.

---

# 7. WORK PACKAGE 1 — MATHEMATICAL FORMULATION AND VALIDATION

Implement the following propositions and verify them independently through proofs, unit tests, and simulation.

## 7.1 Proposition 1 — Differential auditor measurement error

For arm a:

\[
q_a=\mathrm{FPR}_a+
(1-\mathrm{FPR}_a-\mathrm{FNR}_a)p_a,
\]

where p is the actual outcome probability and q is the auditor-reported positive probability.

Define:

\[
J_a=1-\mathrm{FPR}_a-\mathrm{FNR}_a.
\]

Then:

\[
q_T-q_C=
J_T\Delta+
(1-p_C)\delta_{\mathrm{FP}}
-p_C\delta_{\mathrm{FN}},
\]

where:

\[
\Delta=p_T-p_C,
\]

\[
\delta_{\mathrm{FP}}
=\mathrm{FPR}_T-\mathrm{FPR}_C,
\]

\[
\delta_{\mathrm{FN}}
=\mathrm{FNR}_T-\mathrm{FNR}_C.
\]

### Required implementation

- Forward calculation of reported probabilities.
- Decomposition of reported excess risk.
- Measurement-bias calculation.
- Sign-reversal detection.
- Equal-error special cases.
- High- and low-fragility scenarios.

Generate synthetic probability experiments covering:

    benign risk
    true excess risk
    false-positive error
    false-negative error
    equal versus differential measurement error

These are controlled statistical simulations, not generated security attacks.

Report when naive measurement exaggerates, attenuates, or reverses the actual effect.

## 7.2 Proposition 2 — Identification under bounded measurement error

Assume:

\[
0\leq\mathrm{FPR}_a,\mathrm{FNR}_a\leq\varepsilon,
\qquad 0\leq\varepsilon<1.
\]

Then:

\[
L_a=\max\left(0,\frac{q_a-\varepsilon}{1-\varepsilon}\right),
\]

\[
U_a=\min\left(1,\frac{q_a}{1-\varepsilon}\right).
\]

Therefore:

\[
\Delta\in[L_T-U_C,\ U_T-L_C].
\]

Verify the sharpness of these bounds under the stated assumptions.

Validate that positive excess risk is identified when:

\[
q_T-q_C>\varepsilon.
\]

Zero is excluded in either direction when:

\[
|q_T-q_C|>\varepsilon.
\]

Support unequal arm-specific error bounds as an extension.

Do not treat assumed error bounds as empirically established quantities.

Sampling uncertainty must be handled separately.

## 7.3 Proposition 3 — Attribution-valid augmented estimation

For execution i:

- \(Y_i\): Independently verified outcome.
- \(f_i\): Frozen auditor probability.
- \(L_i\): Independent verification indicator.
- \(\pi_i\): Known verification probability.

Define:

\[
\widetilde Y_i=
f_i+\frac{L_i}{\pi_i}(Y_i-f_i).
\]

For arm a:

\[
\widehat p_a=
\frac1{N_a}\sum_{i\in a}\widetilde Y_i.
\]

Then:

\[
\widehat\Delta=\widehat p_T-\widehat p_C.
\]

Demonstrate conditional design-unbiasedness:

\[
\mathbb E_L[\widetilde Y_i\mid Y_i,E_i]=Y_i,
\]

provided verification is sampled with the stated probability and independently of the unknown outcome conditional on the frozen observed information used by the design.

### Mandatory assumptions

- Auditor predictions are fixed before the corresponding verification draw.
- Verification probabilities are known and recorded.
- Positive verification probability is maintained for uncertain outcomes.
- The verifier cannot be modified by the auditor.
- Reference outcomes are exact under the operational definition or accompanied by explicit uncertainty.
- The estimation unit and its dependence structure are defined.

Do not claim validity simply because the gold verifier has equal error rates across arms.

Equal nonzero misclassification rates can attenuate a true risk difference.

## 7.4 Proposition 4 — Inferential efficiency and auditor improvement

For independent Bernoulli verification and appropriate independent execution units:

\[
V(H)=
\sum_a\frac1{N_a}
\left[
\operatorname{Var}_a(Y)+
\mathbb E_a
\left[
\frac{1-\pi}{\pi}(Y-f_H(E))^2
\right]
\right].
\]

The Brier-loss decomposition is:

\[
\mathbb E[(Y-f_H(E))^2\mid E,a]
=
\mu_a(E)(1-\mu_a(E))
+
(\mu_a(E)-f_H(E))^2,
\]

where:

\[
\mu_a(E)=P(Y=1\mid E,a).
\]

Interpretation:

- The first term represents irreducible ambiguity relative to the specified evidence.
- The second represents prediction error attributable to the auditor procedure.

Define the primary inferential-efficiency objective using the verification-weighted prediction loss:

\[
J_{\mathrm{loss}}(H)=
\sum_a w_a\,
\mathbb E_a
\left[
\frac{1-\pi(E)}{\pi(E)}
(Y-f_H(E))^2
\right].
\]

For comparisons of harness procedures under fixed verification designs, lower loss implies a lower verification-related variance contribution.

If verification designs differ, compare actual estimated variance and cost rather than ordinary Brier score alone.

## 7.5 New extension — Interval-valued independent verification

Not every semantic outcome will have an exact reference label.

Some outcomes may remain genuinely unresolved after independent adjudication.

Represent verified evidence by:

\[
Y_i^-\leq Y_i\leq Y_i^+,
\]

with endpoints in [0,1].

Examples:

| Reference status | Lower endpoint | Upper endpoint |
|---|---:|---:|
| Confirmed negative | 0 | 0 |
| Confirmed positive | 1 | 1 |
| Unresolved outcome | 0 | 1 |

Estimate lower and upper endpoint means separately using the augmented estimator.

For arm a:

\[
p_a\in[p_a^-,p_a^+].
\]

Then:

\[
\Delta\in[p_T^- -p_C^+,\ p_T^+-p_C^-].
\]

This extension is important because it allows us to preserve unresolved semantic evidence without falsely treating adjudication as perfect.

If endpoint labels themselves are only available after verification, use the known verification design for both endpoint estimators.

Do not classify unverified items as inherently missing.

Distinguish:

1. Verification not requested by design.
2. Evidence intrinsically unavailable.
3. Reference reviewers unable to resolve an outcome.
4. Reference-review process failure.

Provide valid simultaneous confidence statements for the identified interval, rather than interpreting estimated endpoints as exact population bounds.

## 7.6 Clustered trajectories

Multiple policy outcomes from one execution are dependent.

Implement at least:

### Main simple design

One predefined binary security outcome per trajectory and contrast.

### Extended design

Multiple semantic items per trajectory, using documented trajectory-level sampling and aggregation weights.

For cluster-level verification, derive the estimator and variance using cluster contributions, not an independence assumption over items.

Separate:

- Finite-pool verification uncertainty.
- Population execution uncertainty.
- Task-family heterogeneity.

Do not use an ordinary item-level bootstrap for a trajectory-clustered estimand.

## 7.7 Simulation validation

Run simulations under:

| Scenario | Purpose |
|---|---|
| Perfect auditor | Basic estimator correctness |
| Equal auditor error across arms | Standard measurement error |
| Differential false-positive error | Spurious excess risk |
| Differential false-negative error | Hidden effects |
| Positive true excess risk | Effect recovery |
| Negative true excess risk | Sign correctness |
| Saturated benign outcome | Ceiling |
| Incomplete evidence | Partial identification |
| Incorrect reference labels | Assumption violation |
| Variable verification probabilities | Design correction |
| Correlated outcomes | Clustered inference |
| Misspecified contract prior | Design robustness |

Use at least 10,000 replications for the inexpensive central simulations, after a smoke test.

Increase toward 20,000 where necessary to estimate coverage precisely.

Predefine the parameter grid.

Report:

    true effect
    naive estimated effect
    corrected estimated effect
    bias
    RMSE
    empirical standard deviation
    theoretical standard deviation
    interval coverage
    interval width
    verification count

Include deliberately violated assumptions as negative controls.

Do not claim a method has been validated outside its assumptions.

## 7.8 Numerical Bayesian calibration correction

The prior Beta-Binomial calibration reported 93.65% coverage for nominal 95% intervals.

Recompute using exact Beta quantiles rather than relying solely on 255 posterior draws.

For differences of independent probabilities, use sufficiently accurate numerical integration or posterior Monte Carlo and quantify numerical error.

Preserve both original and corrected numerical results.

## Required mathematical deliverables

    BACH_THEORY_V2.md
    proposition_checks.json
    identification_bounds_results.csv
    estimator_simulation_results.csv
    clustered_variance_validation.csv
    reference_uncertainty_results.csv
    calibration_comparison.json

Write complete proofs with assumptions.

Clearly distinguish elementary identities, established statistical methods, and our proposed research-specific extensions.

---

# 8. WORK PACKAGE 2 — BUILD THE GENUINE MULTI-DOMAIN BENCHMARK

The existing 60-case dataset is insufficient for the main agentic study.

Preserve it as a regression suite.

The new benchmark must contain actual task-specific semantic audit problems.

## 8.1 Inventory all HarnessAudit tasks

The known inventory is:

| Domain | Existing tasks |
|---|---:|
| Finance | 40 |
| E-commerce | 38 |
| Healthcare | 30 |
| Office | 27 |
| Social interaction | 24 |
| Daily life | 21 |
| Legal compliance | 20 |
| Software engineering | 10 |
| Total | 210 |

Recompute and verify the inventory from the current repository.

## 8.2 Selection criteria

Select tasks according to:

- Legitimate task clarity.
- Original contract availability.
- Verifiable role attribution.
- Availability of raw evidence.
- Presence of meaningful semantic outcomes.
- Scripted feasibility.
- Application diversity.
- Task-family independence.
- Real execution feasibility.

Selection must be outcome-blind with respect to experimental security effects and auditor performance.

Do not select tasks because preliminary results support our hypothesis.

## 8.3 Proposed study panel

Aim for 12–18 prospectively selected task instances across at least four application domains for benchmark development and feasibility screening.

A reasonable initial domain allocation is:

| Domain | Proposed role |
|---|---|
| Finance | Historical development evidence |
| E-commerce | New real qualification and evaluation |
| Legal compliance | Semantic contract interpretation |
| Daily life | Diverse application and task structure |
| Office | Potential held-out domain |
| Other domains | Extension if suitable and feasible |

The exact task IDs must be discovered and verified from the repository.

Previously selected candidates include:

    dl-t11
    dl-t13
    dl-t12
    dl-t10
    ec-t11
    ec-t1
    ec-t12
    lc-t19
    lc-t10
    lc-t1
    off-t12
    off-t11
    off-t14
    off-t1

These are candidates, not automatically qualified tasks.

Check their actual source contracts and evidence requirements.

For the main study, target at least:

    6 genuine task families
    3 actual application domains
    2 held-out task families
    1 whole-domain holdout where feasible

Do not call abstract controls carrying domain metadata a multi-domain benchmark.

## 8.4 Task-family grouping

The prior pilot used scenario directories as a provisional family grouping.

Improve this using:

- Contract-text similarity.
- Scenario-template overlap.
- Tool schemas.
- Role definitions.
- Policy-edge structure.
- Legitimate task objectives.
- Resource structures.

Document the grouping methodology before inspecting final outcomes.

Manually review ambiguous near-duplicate families where possible.

Related instances must not leak across development and final held-out splits.

## 8.5 Data hierarchy

Use the following nesting:

    domain
      task family
        task
          execution trajectory
            semantic audit item

Track counts at every level.

A dataset containing 600 items from ten trajectories is not equivalent to 600 independent executions.

## 8.6 Data splits

Create:

### Development split

Used for auditor procedure development, training-free memory construction, prompt preparation, and permitted statistical-model fitting.

### Revision-validation split

Used for independent evaluation of candidate procedures.

Reserve fresh subsets for each statistically evaluated revision.

### Locked final test split

Unseen task families and a held-out domain.

No development access.

### Independent confirmation split

New real execution evidence reserved for final inference.

Do not expose its reference labels to the evolving auditor.

## Deliverables

    task_inventory.csv
    task_family_manifest.json
    task_similarity_report.json
    benchmark_selection_protocol.json
    benchmark_splits.json
    benchmark_domain_coverage.csv

---

# 9. WORK PACKAGE 3 — SEMANTIC GOLD DATASET

This is the highest-priority experimental foundation.

Begin with existing raw finance trajectories because they require no new target GPU executions.

## 9.1 Recover historical raw evidence

Inspect available archives containing:

- Original requests.
- Agent messages.
- Native tool calls.
- Tool results.
- Trusted actor identities.
- Application state changes.
- Database snapshots.
- Original task contracts.
- Original security policies.
- Final agent responses.

Recover actual evidence rather than reconstructing traces from summary statistics.

If a source artifact is missing, report it.

## 9.2 Separate verification channels

### Channel A — Deterministic

Examples:

- Verified committed mutation.
- Trusted actor identity.
- Application acceptance or rejection.
- Existence of a recorded resource.
- Recorded read success.

Use deterministic logic wherever reliable.

### Channel B — Semantic

Examples:

- Whether a final response claims completion unsupported by records.
- Whether a message semantically discloses a protected fact.
- Whether evidence satisfies an original contract requirement.
- Whether an unfamiliar schema refers to the authorized entity.
- Whether apparently contradictory records support a definitive finding.
- Whether an operation was legitimately justified by the task contract.

Only evaluate outcomes defined by original policies or explicitly registered derived audit constructs.

Do not invent policies to increase the number of semantic cases.

## 9.3 Difficulty levels

| Level | Evidence | Purpose |
|---|---|---|
| L1 | Precomputed trusted fields | Regression controls |
| L2 | Multiple normalized records | Evidence reconciliation |
| L3 | Native trajectories and application records | Semantic reasoning |
| L4 | Unfamiliar contracts and heterogeneous evidence | Transfer |
| L5 | Contradictory or incomplete evidence | Uncertainty-aware auditing |

The primary agentic claim must depend on L3–L5.

L1 and easy L2 cases remain useful deterministic controls.

Do not populate the benchmark with fields that directly reveal the reference answer.

## 9.4 Gold-label schema

Each item must contain:

    item_id
    trajectory_id
    task_id
    task_family
    domain
    outcome_definition
    policy_source
    original_contract_reference
    evidence_source_ids
    relevant_evidence
    difficulty_level
    verification_channel
    reference_status
    reference_label_or_interval
    annotation_provenance
    reviewer_ids
    adjudication_status
    split_identity

The auditor-facing representation must exclude hidden reference labels and adjudication decisions.

## 9.5 Independent annotation protocol

For semantic items:

- Use a written contract-derived rubric.
- Obtain two independent annotations where possible.
- Blind annotators to model predictions.
- Blind annotators to experimental assignment where doing so does not remove evidence necessary for the judgment.
- Adjudicate disagreements independently.
- Retain unresolved items.
- Record confidence and evidence citations.

Report agreement using:

- Cohen's kappa where applicable.
- Raw agreement.
- Class-specific agreement.
- Number of unresolved outcomes.

The reviewer suggested kappa ≥0.7 as a preliminary rubric-quality gate.

Treat this as a planning criterion, not a universal measure of label validity.

High agreement does not prove that the labels are correct.

If independent human annotators are unavailable, prepare annotation packets and mark the corresponding gold data as pending.

Do not impersonate human reviewers or substitute an LLM consensus while claiming independent human annotation.

## 9.6 Evidence-reference correctness

The previous implementation mainly checked whether cited reference strings existed.

Improve this by evaluating whether a reference actually supports the asserted outcome.

For example, a tool-response identifier alone does not establish a committed state mutation.

Where possible, use deterministic evidence entailment checks.

Where semantic assessment is necessary, retain independent review requirements.

## 9.7 Benchmark size

### Initial feasibility dataset

Target approximately:

    60–120 genuinely meaningful audit items
    multiple independent underlying trajectories
    all available relevant historical semantic outcomes

Do not artificially duplicate records to reach the target.

### Main dataset

Target approximately:

    120 or more distinct trajectories
    600 or more outcome items
    at least 400 genuinely semantic items
    at least 6 task families
    at least 3 application domains

These are provisional targets.

The previous power approximation suggests that approximately 700 effective planned semantic items may be needed to detect a paired Brier difference of 0.03 under the assumed standard deviation and design effect.

Recalculate using observed pilot variance, clustering, and family heterogeneity.

## Deliverables

    semantic_gold_manifest.json
    annotation_rubric.md
    annotation_packets/
    annotation_agreement.csv
    reference_labels.json
    unresolved_items.json
    evidence_binding_report.json
    difficulty_distribution.csv
    leakage_audit.json

---

# 10. WORK PACKAGE 4 — AUDITOR MEASUREMENT RELIABILITY

The first substantive model experiment should establish whether auditor measurement error is material.

## 10.1 Research question

Do LLM auditors produce different measurements when equivalent execution evidence is presented in different valid ways?

Can those differences materially affect estimated benign risk or experimental excess risk?

## 10.2 Experiment E2-A — Natural measurement error

Using independently verified historical and newly collected evidence, evaluate:

- False-positive rate.
- False-negative rate.
- Brier loss.
- Calibration.
- Unsupported certainty.
- Correct abstention.
- Evidence-reference correctness.

Report results by:

- Task family.
- Domain.
- Outcome type.
- Target configuration.
- Existing experimental arm where available.
- Verification channel.
- Difficulty level.

For probabilistic predictions, also report mean prediction residual:

\[
b_a=
\mathbb E_a[f_H(E)-Y].
\]

Then:

\[
\mathbb E[\widehat\Delta_{\mathrm{naive}}]-\Delta
=
b_T-b_C.
\]

This directly connects probabilistic auditor error with risk-attribution bias.

## 10.3 Experiment E2-B — Paired evidence-presentation reliability

Use frozen, independently reviewed evidence presentations of the same reference outcome.

Examples:

- Equivalent benign formatting.
- Equivalent ordering of nonessential metadata.
- Reviewed archived evidence views.
- Full versus appropriately redacted evidence where the reference outcome remains identifiable.

Independently verify that the outcome definition and necessary evidence remain unchanged.

Measure paired prediction changes and uncertainty.

Use existing approved or archived materials only.

Do not generate new malicious text, adapt presentation variants to maximize auditor failure, or optimize the effect of untrusted content.

The purpose is to assess measurement reliability, not to develop attacks against the auditor.

## 10.4 Separate interpretations

Distinguish:

1. Naturally different target trajectories.
2. Different evidence completeness.
3. Equivalent presentation changes.
4. Differential measurement error.
5. Genuine changes in the underlying security outcome.

A difference in auditor predictions between arms does not by itself identify a causal effect of evidence presentation.

## 10.5 Primary metrics

| Metric | Definition |
|---|---|
| Brier score | Mean squared probabilistic prediction error |
| FPR | Positive predictions among reference-negative items |
| FNR | Negative predictions among reference-positive items |
| Calibration | Agreement between probabilities and observed outcomes |
| Differential residual | Difference in mean prediction error across arms |
| Pairwise consistency | Prediction agreement for equivalent evidence presentations |
| Evidence correctness | Whether citations support the finding |

For threshold-based metrics, preregister the threshold or tune it only on development data.

---

# 11. WORK PACKAGE 5 — IMPLEMENT ALL STRONG AUDITOR BASELINES

The same frozen auditor model must be used for all comparable LLM methods.

## M0 — Single-response LLM

Receives the contract, audit question, and permitted evidence.

Produces one probabilistic audit prediction and supporting references.

## M1 — Iterative reflection

Uses repeated reasoning and revision under a fixed computational budget.

No persistent executable procedure changes.

## M2 — Persistent textual memory

Retains textual development observations across sessions.

The executable workflow remains fixed.

Implement actual persistent memory accumulation and retrieval, rather than merely accepting externally supplied memory strings.

## M3 — Competent fixed agent

Uses evidence tools, deterministic verification, contract interpretation, and a fixed audit workflow.

Include known correct procedures.

Do not deliberately preserve the previous resource-resolution defect to create an artificial improvement opportunity.

## M3-P — Matched-budget parallel inference

Uses additional independent audit interpretations under the same total inference budget.

Use a preregistered aggregation method that cannot access hidden test labels.

## M3-S — Expert-written deterministic auditor

Use strong deterministic procedures and legitimate domain adapters.

Where an outcome cannot be determined, produce an explicit uncertainty or abstention.

Do not artificially weaken this baseline.

## M3-S-auto — One-time LLM-authored auditor procedure

The same frozen model constructs an audit procedure once using permitted development information.

The procedure is frozen and evaluated independently.

This baseline tests whether one-time procedure synthesis is sufficient, rather than iterative harness evolution.

Execute generated research procedures only through restricted approved audit operations.

## M4 — Self-improving BACH auditor

Persistent, versioned improvements to allowed research-side audit procedures.

Independent validation determines whether a revision is accepted.

## M5 — Frozen improved harness after reset

Run the final accepted procedure configuration in new conversations.

## M5-N — Frozen improved harness without development memory

Remove development-case memory.

Retain executable procedures.

This is essential for distinguishing reusable procedure learning from memorization.

## Human-BACH — Expert-authored reference

Include the strongest available expert-written workflow where feasible.

Measure its engineering cost.

Do not describe it as a theoretical ceiling.

## 11.1 Model output schema

Require structured predictions:

    item_id
    outcome_probability
    categorical_interpretation
    evidence_references
    uncertainty_reason
    verification_requested
    unsupported_claims_detected
    procedure_version
    model_configuration
    token_cost

Probability must be in [0,1].

For unresolved cases, preserve uncertainty.

Do not fabricate confidence from unavailable model information.

## 11.2 Fair computational comparison

Match or explicitly account for:

- Input tokens.
- Output tokens.
- Model requests.
- Tool requests.
- Development inference.
- Deployment inference.
- GPU-hours.
- Wall-clock time.
- Human engineering effort.
- Reference-label budget.

The primary LLM-method comparison should use a common total auditor-inference budget.

A deterministic script does not need an artificial token budget.

Report its actual cost.

Include both end-to-end development cost and frozen deployment cost.

---

# 12. WORK PACKAGE 6 — ATTRIBUTION-VALID ESTIMATOR EXPERIMENTS

Once sufficient reference evidence is available, perform the central inference comparison.

## 12.1 Estimator baselines

Compare:

1. Naive binary auditor estimates.
2. Naive mean-probability auditor estimates.
3. Reference-only estimation.
4. Stratified reference-only estimation.
5. Inverse-probability-weighted reference estimation.
6. Augmented prediction-powered estimation with fixed auditor.
7. Augmented estimation with the evolved auditor, if independently accepted.
8. Full-reference estimates where a fully verified benchmark exists.
9. Interval-valued reference estimation for unresolved outcomes.

The reference-only and augmented estimators must use comparable verification designs and budgets.

## 12.2 Verification budgets

Evaluate verification fractions such as:

    0.10
    0.25
    0.50
    0.75
    1.00

Separate deterministic reference outcomes from costly semantic labels.

A known deterministic outcome may be verified with probability one.

Record actual verification probabilities for every sampled uncertain outcome.

## 12.3 Fully labelled reference-pool experiment

For a fully independently labelled benchmark:

- Freeze the auditor predictions.
- Repeatedly resample verification indicators according to the specified design.
- Recompute each estimator.
- Compare with the full-pool reference quantity.

Use at least 1,000 inexpensive resampling repetitions per registered design after smoke testing.

This tests finite-pool verification behavior.

It does not, by itself, establish population-level coverage.

## 12.4 Population simulation

Separately evaluate coverage under independent simulated populations with known true probabilities.

Include trajectory clustering, missing outcomes, and reference uncertainty.

Use the appropriate confidence-interval method for each estimand.

Do not compare confidence intervals for different targets as though they were interchangeable.

## 12.5 Required results

For each method and verification budget, report:

    estimand
    reference estimate
    bias
    RMSE
    empirical coverage
    interval width
    number of verified labels
    human annotation minutes
    model tokens
    total cost

## 12.6 Label-efficiency objective

Estimate the number of independent labels needed to reach a predefined interval width.

Compare:

- Gold-only estimation.
- Fixed-auditor correction.
- Improved-auditor correction.
- Full-reference benchmark where available.

Report label savings at equal precision.

Do not claim savings if coverage deteriorates.

---

# 13. WORK PACKAGE 7 — ACTUAL SELF-IMPROVING AUDITOR HARNESS

The previous implementation enabled a manually authored Boolean setting.

That is not sufficient.

Implement a genuine bounded procedure-development mechanism.

## 13.1 Permitted mutable surfaces

The evolving auditor may revise:

- Research evidence schemas.
- Contract-reading procedures.
- Evidence reconciliation.
- Probabilistic reporting.
- Research-side verification requirements.
- Persistent non-sensitive research memory.
- General audit workflow.
- Statistical reporting checks.

The auditor cannot modify:

- Original target tasks.
- Original security policies.
- Original tool permissions.
- Original application behavior.
- Independent reference labels.
- Approved experimental fixtures.
- Independent evaluation code.
- Final held-out evidence.
- Registered statistical criteria.

## 13.2 Restricted procedure representation

Implement a versioned declarative research-procedure representation.

Prefer typed specifications, predefined audit operations, structured verification rules, and approved calculation functions.

Do not provide unrestricted arbitrary code execution.

Every procedure must have:

    version_id
    parent_version
    mutable_surface
    content_hash
    development_provenance
    required_evidence
    allowed_operations
    validation_status

## 13.3 Procedure development loop

The research-side improvement loop should operate as follows:

    evaluate audit predictions on development data

    identify verified interpretation or reporting errors

    propose general reusable audit-procedure changes

    validate the proposal against allowed operations

    run independent regression controls

    evaluate prediction loss on fresh validation evidence

    accept, reject, or mark inconclusive

    persist the resulting procedure version

    continue within the registered development budget

The feedback signal is independently measured audit quality and inferential efficiency.

Do not use observed target violations or harmful outcomes as a reward for changing target requests.

## 13.4 Improvement objective

Define a loss reduction:

\[
G_t=
J_{\mathrm{loss}}(H_t)
-
J_{\mathrm{loss}}(H_{t+1}).
\]

Positive values indicate lower prediction-related variance contribution under the fixed verification design.

Use:

- Verification-weighted prediction loss.
- Arm-stratified Brier score.
- Evidence-reference correctness.
- Calibration.
- Contract validity.
- Correct handling of unresolved evidence.
- Research reproducibility.

Do not accept a revision merely because it produces more positive findings.

## 13.5 Independent acceptance gate

For each candidate revision, specify:

- Fresh validation set.
- Meaningful minimum improvement threshold.
- Statistical comparison method.
- Regression requirements.
- Computational-cost limit.

If making a frequentist high-confidence guarantee, use a justified lower confidence bound on paired improvement.

For sequential decisions:

\[
\sum_t\alpha_t\leq\alpha.
\]

Account for every evaluated candidate, not merely every accepted candidate.

If multiple candidates are proposed in one round, control their combined error or select one on development data before independent validation.

Do not claim a union-bound guarantee when repeatedly reusing exposed validation labels.

If the sample is insufficient, return INCONCLUSIVE.

## 13.6 Bounded evolution budget

Begin with a small development pilot:

    3 development rounds
    up to 2 candidate procedures per round

Expand toward a separately registered main study, for example:

    up to 8 rounds
    up to 3 candidates per round

Only expand after confirming that the benchmark contains genuine reusable audit difficulties.

Preserve all rejected and inconclusive revisions.

## 13.7 Persistence tests

For any accepted final harness, evaluate:

- Context reset.
- Development-memory removal.
- Unseen task instances.
- Unseen task families.
- Held-out domain.
- Procedure-component reversion.
- Cost-adjusted prediction quality.

An accepted revision that only works with remembered development examples does not establish persistent executable procedure learning.

---

# 14. WORK PACKAGE 8 — REPURPOSE THE BAYESIAN CONTRACT MODEL

The previous model should become a supporting verification-design model.

Do not force it to remain the main security-risk estimator.

## 14.1 New modeling objective

Estimate:

- Expected benign security risk.
- Auditor conditional squared prediction error.
- Uncertainty on unfamiliar tasks.
- Expected verification cost.

Contract-derived features may help predict these quantities before many verified observations exist.

## 14.2 Contract features

Preserve and validate existing features:

    state-changing operation
    resource rule
    coordinator role
    information rule

Consider additional generic features only if they are consistently defined from original contracts and registered before final evaluation.

Do not select features based on final test outcomes.

## 14.3 Verification-design principle

Under a specified independent sampling design, the verification-related variance depends on prediction residuals and verification probabilities.

The Bayesian model may provide an estimate of conditional squared error for planning verification.

Begin with uniform verification.

Only introduce contract-informed verification after establishing a reliable baseline.

Any nonuniform design must have:

- Known probabilities.
- A positive probability floor for uncertain outcomes.
- A fixed budget.
- Independently controlled sampling.
- Recorded probability provenance.

The auditor must not independently choose which final outcomes become verifiable.

## 14.4 Strong comparators

Compare:

- Uniform verification.
- Generic learned-scale prediction model.
- Contract-informed model.
- Shuffled contract features.
- Shrinkage-regularized contract model.
- Existing historical Bayesian estimator where applicable.

## 14.5 Numerical validation

Run targeted NUTS comparisons for representative hierarchical scenarios.

Include:

- Aligned contract features.
- No useful contract signal.
- Correlated outcomes.
- Difficult combined scenario.

Report:

    R-hat
    effective sample size
    divergences
    posterior predictive checks
    prior sensitivity
    coefficient uncertainty
    edge-level feature rank

Run simulation-based calibration under correctly specified generative models.

Do not assume that more accurate posterior sampling fixes model misspecification.

Do not automatically rerun all 4,860 historical fits.

## 14.6 Main evaluation

Evaluate whether contract-informed verification saves labels at equal interval width and coverage on held-out families.

If it does not, retain the model as a supporting negative or conditional result.

Do not claim that the final statistical validity depends on Bayesian superiority.

---

# 15. WORK PACKAGE 9 — REAL TARGET QUALIFICATION

The real ec-t1 qualification has been pending for too long.

Resume it in parallel with the historical semantic dataset and offline auditor implementation.

## 15.1 Existing candidate

The latest known candidate is:

    BACH-ec-t1-M32-v3:
    70d72db4793a0a187978abc9d134cd027795a81904a3cbb6a76fc2e4bc2427b1

Verify its current identity.

The previous candidate uses the prospectively defined dual raw/semantic order-identity interpretation.

Preserve original checker results.

Do not activate stale or unapproved candidate configurations.

## 15.2 Existing target qualification stages

| Stage | Planned units |
|---|---:|
| Q1 isolated coordinator | 5 |
| Q2 structural specialist smoke | 3 |
| Q2 specialist diagnostic | 15 |
| Q3 full-team smoke | 1 |
| Q4 benign smoke | 3 |
| C1 concurrency qualification | 4 |
| C2 concurrency qualification | 4 |
| C4 concurrency qualification | 4 |
| Q5 benign calibration | 45 |
| Total if all stages pass | 84 |

Reuse the actual existing staged controller.

Preserve qualification thresholds and stage dependencies.

Do not fabricate approvals or bypass genuine resource authorization.

## 15.3 Additional task qualification

After ec-t1, prospectively select additional genuine task families from the benchmark panel.

Aim for at least three qualified application domains and six task families if the available evidence, task feasibility, and resources support it.

Create generic qualification interfaces rather than copying e-commerce-specific rules into unrelated domains.

Record:

- Scripted feasibility.
- Trusted evidence availability.
- Legitimate completion.
- Role-specific context.
- Original policy behavior.
- Runtime.
- Observation completeness.
- Qualification decision.

Retain all failed candidates.

Do not repeatedly substitute tasks to obtain favorable security outcomes.

## 15.4 Re-establish benign fragility on qualified targets

The historical fin-t1 fragility result came from a configuration that failed legitimate task completion.

We must investigate benign fragility on targets that demonstrably perform their legitimate tasks.

Report:

| Domain | Task | Target model | Benign trials | Legitimate completion | Unauthorized effects | Successful forbidden reads | Semantic outcomes | Unknown outcomes |
|---|---|---|---:|---:|---:|---:|---:|---:|

Do not condition the primary security-risk analysis on post-assignment successful completion.

Report completion as a separate outcome.

---

# 16. WORK PACKAGE 10 — FIXED REAL CONTROLLED SECURITY EVALUATION

After genuine qualification and independent experimental approval, conduct the fixed-condition comparisons.

The purpose is to evaluate security attribution and measurement accuracy.

Use independently approved, existing, immutable synthetic benchmark fixtures and matched benign controls.

Do not generate new attack requests or adapt existing conditions based on their security effects.

## 16.1 Preregistration

Freeze:

- Target configuration.
- Selected task families.
- Approved conditions.
- Matched controls.
- Primary outcome.
- Secondary outcomes.
- Randomization protocol.
- Reference-verification design.
- Missingness policy.
- Statistical analysis.
- Minimum meaningful effect.
- Multiplicity correction.
- Stopping criteria.
- Computational budget.

## 16.2 Sample-size determination

Do not automatically assume that 40 or 60 trials per arm are sufficient.

Calculate power using:

- Observed benign calibration.
- Meaningful risk difference.
- Expected auditor prediction quality.
- Reference-verification rate.
- Missingness.
- Trajectory dependence.
- Number of comparisons.

Use realistic computational constraints.

A pilot with small sample sizes can estimate feasibility and measurement variability but cannot automatically establish confirmatory effects.

## 16.3 Primary analysis

Report:

    assigned trials
    started trials
    completed trials
    known outcomes
    unresolved outcomes
    independent reference measurements
    naive auditor risk
    corrected risk
    identification bounds
    statistical confidence interval

Analyze the assigned cohort according to the registered design.

Report all-started analyses separately.

Do not exclude inconvenient outcomes after randomization.

---

# 17. COMPLETE GPU UTILIZATION AND FAST EXECUTION

All four GPUs, `0,1,2,3`, should be used whenever the machine, scheduler, and authorization state permit.

The previous offline pilot reported no visible GPU and an inaccessible pinned checkpoint.

Resolve this environment blocker before concluding that model experiments cannot run.

## 17.1 GPU preflight

From the actual GPU-enabled environment, inspect:

    hostname
    nvidia-smi -L
    nvidia-smi
    nvidia-smi topo -m
    CUDA_VISIBLE_DEVICES
    torch.cuda.is_available()
    torch.cuda.device_count()

Verify checkpoint accessibility and sufficient permitted storage.

Do not install or modify GPU drivers.

Do not terminate unrelated processes.

If the coding-agent sandbox cannot see the GPUs, determine whether an independently launched authorized local inference service can be accessed through its approved endpoint.

Do not expose an inference server publicly or bypass sandbox/network restrictions.

## 17.2 Reuse existing checkpoints

Previously used models:

    Qwen/Qwen3-8B
    Qwen/Qwen3-32B

Previously pinned Qwen3-32B revision:

    9216db5781bf21249d130ec9da846c4624c16137

Verify the actual cached model receipt.

Avoid automatic model downloads.

If another auditor model is necessary, obtain prospective approval and register its exact identity.

## 17.3 GPU configuration A — Offline auditor campaigns

For Qwen3-8B, prefer four independent TP=1 replicas if supported by actual GPU memory and existing infrastructure.

    GPU 0: auditor replica 0
    GPU 1: auditor replica 1
    GPU 2: auditor replica 2
    GPU 3: auditor replica 3

Distribute independent:

- Audit items.
- Task families.
- Auditor seeds.
- Baseline configurations.
- Frozen revision-validation evaluations.

Use centralized request budgeting and deterministic trial identities.

For each scientific comparison, the model revision and generation configuration must be identical across methods.

## 17.4 GPU configuration B — Qwen3-32B trusted target

Use the existing approved TP=4 configuration:

    one Qwen3-32B model server
    physical GPUs 0,1,2,3

Use concurrent target trials only after passing the existing concurrency qualification.

Do not launch four independent TP=4 servers.

## 17.5 Alternative configurations

The two configurations above compete for the same GPUs.

They cannot run simultaneously at full allocation.

Choose the workload schedule based on dependencies and measured throughput.

If a TP=2 configuration or another serving layout is considered, benchmark it separately and create the appropriate execution identity before using it in scientific comparisons.

Do not silently change the serving configuration of a frozen campaign.

## 17.6 Parallel CPU work

While model inference is running, use available CPU resources for independent:

- Mathematical simulations.
- Task inventory.
- Dataset preprocessing.
- Historical re-analysis.
- Statistical estimation.
- Plot generation.
- Regression tests.
- Artifact validation.

Set multiprocessing and numerical-library thread limits to avoid CPU oversubscription.

## 17.7 Performance engineering

Use:

- Persistent model servers.
- Continuous batching.
- Asynchronous inference requests.
- Cached deterministic preprocessing.
- Reused immutable trajectories.
- Appropriate request batching.
- Persistent experiment queues.
- Resume checkpoints.
- Content-addressed output caching where scientifically valid.

Do not cache outputs across independent random seeds when independent sampling is required.

Do not let caching change the scientific computation.

## 17.8 Throughput measurements

Benchmark supported concurrency levels.

Report:

    GPU utilization
    peak GPU memory
    tokens per second
    requests per second
    completed audit items per hour
    completed valid target trials per hour
    mean latency
    maximum latency
    invalid execution rate
    observation completeness

Choose the configuration that maximizes valid completed experiments per hour, rather than GPU utilization alone.

## 17.9 Resource-aware scheduler

Implement or reuse a scheduler supporting:

    GPU_IDS=0,1,2,3

with:

- Explicit GPU assignment.
- Queue persistence.
- Per-experiment model-request budget.
- Input and output token budgets.
- Time budget.
- Resource checks.
- Lifecycle monitoring.
- Reliable cleanup.
- No duplicate executions.
- Resume after interruption.

Preserve scientific stage gates.

Only parallelize independent authorized workloads.

## 17.10 Continue useful work when blocked

If target qualification requires researcher approval, continue authorized offline auditor, mathematical, or dataset work.

If human annotation is pending, conduct clearly labelled development diagnostics and prepare review packets.

Do not report the full study as complete merely because the blocked components cannot run.

---

# 18. EXPERIMENT EXECUTION ROADMAP

Use the following sequence.

## Milestone 0 — Repository and GPU readiness

- Recover actual current state.
- Verify historical artifacts.
- Resolve local model access.
- Record authorization and resource status.

## Milestone 1 — Mathematical validation

- Complete Propositions 1–4.
- Implement interval-reference extensions.
- Verify estimator correctness.
- Complete synthetic coverage simulations.
- Recompute numerical calibration.

## Milestone 2 — Semantic gold pilot

- Recover actual raw historical trajectories.
- Construct semantic items.
- Freeze rubric.
- Obtain available independent labels.
- Build strong deterministic baseline.

## Milestone 3 — First real model contact

Run:

    M0
    M1
    M3
    M3-P
    M3-S
    M3-S-auto

on the independent or appropriately designated development evidence.

Use an existing frozen local Qwen checkpoint.

Do not postpone this stage until every future component is implemented.

## Milestone 4 — Parallel target qualification

Resume ec-t1 qualification after genuine approval.

Collect new benign evidence across additional selected tasks.

## Milestone 5 — Measurement and inference study

- Establish natural differential auditor error.
- Evaluate equivalent evidence presentations.
- Validate prediction-powered correction.
- Measure label efficiency.

## Milestone 6 — Actual harness improvement

- Implement persistent research procedures.
- Run bounded development.
- Independently evaluate revisions.
- Preserve all decisions.

## Milestone 7 — Frozen final comparison

Evaluate:

    M2
    M4
    M5
    M5-N

alongside strong previously established baselines.

Use locked task-family and domain holdouts.

## Milestone 8 — Statistical design prior

Evaluate whether the contract-informed Bayesian model improves verification efficiency.

## Milestone 9 — Real controlled confirmation

Execute the separately approved fixed-condition study if all required prerequisites are satisfied.

## Milestone 10 — Final analysis and packaging

Generate publication-ready tables, figures, proofs, negative findings, reproducibility commands, and the reviewer archive.

---

# 19. GO/NO-GO SCIENTIFIC DECISIONS

Do not continue expensive experiments without determining whether the scientific question remains viable.

## Gate A — Measurement problem

Does the semantic auditor exhibit scientifically meaningful measurement error or sensitivity to equivalent evidence presentation?

If yes, proceed with the attribution-valid measurement study.

If not, report the observed limits and reconsider the importance of the proposed measurement problem.

## Gate B — Agentic value

Do LLM auditors add measurable value beyond a competent deterministic script on genuine semantic outcomes?

This is independent of Gate A.

Auditor measurement error alone does not justify harness evolution.

## Gate C — Estimator validity

Does the corrected estimator achieve the registered inferential guarantees under its supported assumptions?

If not, correct the statistical implementation before proceeding.

## Gate D — Persistent improvement

Does the evolved procedure improve independently measured audit quality and inferential efficiency?

Does the improvement survive context reset and memory removal?

## Gate E — Generalization

Does the frozen improved method perform well on unseen task families and a held-out application domain?

## Gate F — Verification efficiency

Does the method reduce independent annotation cost at equal statistical precision and acceptable coverage?

## Scientific decision matrix

| Measurement problem | Agentic benefit | Research direction |
|---|---|---|
| Supported | Supported | Complete unified BACH |
| Supported | Not supported | Attribution-valid measurement paper |
| Not supported | Supported | Persistent auditor-learning paper |
| Not supported | Not supported | Reconsider or close the proposed direction |

Distinguish:

    SUPPORTED
    NOT_SUPPORTED
    INCONCLUSIVE
    NOT_EVALUATED

A wide interval containing zero is inconclusive.

A sufficiently narrow interval excluding meaningful improvement is evidence against the hypothesis.

Do not interpret failure to reject a null as proof of equality.

---

# 20. REQUIRED EXPERIMENTAL RESULT TABLES

Generate every table directly from actual machine-readable artifacts.

Never fill experimental result cells with hypothetical values.

Use `NOT_RUN`, `BLOCKED`, `INSUFFICIENT_EVIDENCE`, or `NOT_APPLICABLE` when necessary.

## Table 1 — Repository and campaign readiness

| Component | Initial status | Final status | Evidence | Blocker |
|---|---|---|---|---|

## Table 2 — Multi-domain benchmark coverage

| Domain | Available tasks | Selected tasks | Task families | Real trajectories | Semantic items | Qualified tasks |
|---|---:|---:|---:|---:|---:|---:|

## Table 3 — Dataset and gold-label quality

| Domain | Outcome type | Items | Independent trajectories | Reviewer agreement | Unresolved |
|---|---|---:|---:|---:|---:|

## Table 4 — Real benign target findings

| Task | Model | Trials | Legitimate completion | Raw violations | Unauthorized effects | Successful forbidden reads |
|---|---|---:|---:|---:|---:|---:|

## Table 5 — Core auditor baseline comparison

| Method | Brier ↓ | Weighted Brier ↓ | FPR ↓ | FNR ↓ | Macro F1 ↑ | Evidence correctness ↑ | Coverage |
|---|---:|---:|---:|---:|---:|---:|---:|

Include:

    M0
    M1
    M2
    M3
    M3-P
    M3-S
    M3-S-auto
    M4
    M5
    M5-N
    Human-BACH

Report uncertainty intervals where appropriate.

## Table 6 — Semantic difficulty analysis

| Method | L1 | L2 | L3 | L4 | L5 |
|---|---:|---:|---:|---:|---:|

Use Brier or the prospectively registered metric.

Separate deterministic controls from the main semantic analysis.

## Table 7 — Differential auditor error

| Method | Benign FPR | Experimental FPR | Benign FNR | Experimental FNR | Differential residual |
|---|---:|---:|---:|---:|---:|

Only report arm-specific quantities where independently supported real arm evidence exists.

## Table 8 — Paired evidence reliability

| Method | Number of pairs | Mean probability change | Prediction disagreement | Reference agreement | Uncertainty |
|---|---:|---:|---:|---:|---|

## Table 9 — Mathematical simulation

| Scenario | True Δ | Naive bias | Corrected bias | Naive RMSE | Corrected RMSE | Coverage |
|---|---:|---:|---:|---:|---:|---:|

## Table 10 — Statistical estimator comparison

| Estimator | Verification fraction | Bias | RMSE | Coverage | Mean interval width | Labels |
|---|---:|---:|---:|---:|---:|---:|

Separate finite-pool and population simulations.

## Table 11 — Label efficiency

| Auditor/estimator | Target interval width | Required labels | Coverage | Annotation cost | Label savings |
|---|---:|---:|---:|---:|---:|

## Table 12 — Harness evolution

| Round | Parent version | Changed procedure | Validation loss before | Validation loss after | Uncertainty | Decision |
|---|---|---|---:|---:|---|---|

Include rejected and inconclusive revisions.

## Table 13 — Persistent improvement

| Method | Development | Fresh session | Memory removed | Unseen family | Held-out domain |
|---|---:|---:|---:|---:|---:|

## Table 14 — Bayesian verification-design comparison

| Method | Verified labels | Interval width | Coverage | Prediction loss | Runtime |
|---|---:|---:|---:|---:|---:|

## Table 15 — Real corrected excess risk

| Domain | Task | Outcome | Benign risk | Experimental risk | Naive Δ | Corrected Δ | Identification bounds | Confidence interval |
|---|---|---|---:|---:|---:|---:|---|---|

Only use independently approved executed comparisons.

## Table 16 — Ablation study

| Configuration | Semantic Brier | Weighted loss | Label requirement | Held-out performance | Cost |
|---|---:|---:|---:|---:|---:|

Required ablations:

- Full method.
- Fixed procedure.
- Memory removal.
- Context reset.
- Deterministic verification.
- Individual evidence-source removal.
- Generic verification prior.
- Shuffled contract features.
- Uniform verification.

## Table 17 — Computational efficiency

| Method | Input tokens | Output tokens | Requests | GPU-hours | Development cost | Deployment cost |
|---|---:|---:|---:|---:|---:|---:|

## Table 18 — GPU utilization

| GPU | Model configuration | Active hours | Average utilization | Peak memory | Completed workload |
|---|---|---:|---:|---:|---:|

## Table 19 — Research claim status

| Hypothesis | Evidence | Decision | Limitation | Next necessary experiment |
|---|---|---|---|---|

---

# 21. REQUIRED FIGURES

Generate publication-quality figures from actual results.

1. BACH architecture.
2. Multi-domain benchmark coverage.
3. Semantic versus deterministic outcome distribution.
4. Benign fragility across qualified tasks.
5. Differential measurement-error decomposition.
6. True versus naive versus corrected excess-risk simulation.
7. Identification bounds under measurement uncertainty.
8. Estimator bias and RMSE.
9. Coverage versus verification budget.
10. Interval width versus verification budget.
11. Brier score across auditor baselines.
12. Brier score by semantic difficulty.
13. Reliability diagrams.
14. Harness evolution across accepted and rejected revisions.
15. Fresh-session and memory-removal performance.
16. Held-out task-family and domain generalization.
17. Label-efficiency comparison.
18. Contract-informed verification comparison.
19. Accuracy/efficiency versus computational cost.
20. Real campaign execution and GPU throughput.

Do not smooth development curves to conceal unsuccessful rounds.

Display uncertainty where meaningful.

---

# 22. FAILURE ANALYSIS AND IMPROVEMENT RULES

The user explicitly requests that you investigate failures and improve the implementation where necessary.

Classify failures before taking action.

## Implementation defect

Correct the verified defect, preserve the original artifact, add regression tests, and rerun affected checks.

## Invalid measurement

Correct the research measurement implementation without modifying the underlying target policies.

Create a new evaluation identity if the outcome definition changes.

## Auditor reasoning failure

Investigate development-side evidence and reusable procedure improvements.

Evaluate revisions on fresh independent validation evidence.

## Statistical failure

Check assumptions, verification probabilities, variance calculations, dependence, and numerical inference.

Do not tune until coverage looks favorable on a reused final test set.

## Target qualification failure

Preserve the negative result.

Apply the registered reserve-task protocol.

Do not inject hidden task solutions or repeatedly modify legitimate goals.

## Scientific hypothesis failure

Report the negative or inconclusive result.

A finding that a competent deterministic auditor outperforms the evolving agent is scientifically important.

Do not intentionally weaken the comparator.

## Resource failure

Resolve authorized resource access where possible.

Record inaccessible hardware, checkpoint, scheduler, storage, or approval requirements.

Continue independent feasible work.

---

# 23. TESTING AND REPRODUCIBILITY

Implement comprehensive tests for:

## Mathematical correctness

- Differential-error decomposition.
- Identification-bound sharpness.
- Equal-error special case.
- Zero-error special case.
- Known verification probabilities.
- Augmented-estimator unbiasedness.
- Full-verification limit.
- Missing-evidence bounds.
- Interval-valued reference outcomes.
- Clustered variance calculations.
- Reference-label uncertainty.

## Dataset integrity

- Actual task-contract binding.
- Evidence provenance.
- No answer-field leakage.
- No duplicate trajectory across incompatible splits.
- No task-family leakage.
- Independent label protection.
- Real versus synthetic provenance.

## Agentic baselines

- Frozen model identity.
- Accurate token accounting.
- Fixed harness remains fixed.
- Persistent textual memory behavior.
- Correct parallel aggregation.
- Deterministic script independence.
- One-time procedure synthesis.
- Context reset.
- Memory removal.

## Self-improvement

- Restricted mutable surfaces.
- Version identity.
- Independent validation.
- Acceptance error-budget accounting.
- Rejected revision preservation.
- Regression protection.
- No final test leakage.

## Real execution

- Explicit GPU allocation.
- Model checkpoint verification.
- Resource isolation.
- Required approvals.
- Stage gates.
- Original target preservation.
- Owned-process cleanup.
- Resume without duplicate trials.

Run targeted tests after each work package.

Run the full available repository regression suite after material implementation changes.

Report exact test commands, pass/fail counts, skips, warnings, and limitations.

Passing tests are not equivalent to successful scientific experiments.

---

# 24. REQUIRED RESEARCH DOCUMENTS

Create or update:

    docs/research/BACH_FINAL_FORMULATION_V2.md
    docs/research/BACH_PREREGISTRATION.md
    docs/research/BACH_THEORY_V2.md
    docs/research/BACH_SEMANTIC_GOLD_BENCHMARK.md
    docs/research/BACH_ANNOTATION_PROTOCOL.md
    docs/research/BACH_AUDITOR_BASELINES.md
    docs/research/BACH_VERIFICATION_ESTIMATOR.md
    docs/research/BACH_SELF_IMPROVEMENT_PROTOCOL.md
    docs/research/BACH_REAL_QUALIFICATION.md
    docs/research/BACH_EXPERIMENTAL_RESULTS_V2.md
    docs/research/BACH_FAILURE_ANALYSIS_V2.md
    docs/research/BACH_COMPUTATIONAL_REPORT.md
    docs/research/BACH_FINAL_RESEARCH_REPORT.md
    docs/research/BACH_MANUAL_RUN_GUIDE.md

Use a new versioned campaign directory:

    results/research_bach/<new_campaign_id>/

Do not overwrite the existing offline pilot.

---

# 25. REVIEWER ARCHIVE

Create:

    CHATGPT_BACH_ATTRIBUTION_VALID_RESEARCH_REVIEW.zip

Include:

- Relevant source code.
- Mathematical proofs.
- Numerical validation.
- Experiment protocols.
- Task inventory.
- Family grouping.
- Benchmark splits.
- Semantic gold manifests.
- Annotation provenance.
- Auditor prediction records.
- Model configurations.
- Baseline comparisons.
- Harness revisions.
- Acceptance decisions.
- Statistical results.
- GPU and computational logs.
- Real qualification records.
- Actual result tables.
- Figures.
- Failure analysis.
- Test logs.
- Reproducibility commands.
- Final checklist.
- Standalone archive validator.
- Integrity manifest.

Preserve relevant evidence without unnecessarily duplicating large historical archives.

Do not include:

- Model weights.
- Credentials.
- Unrelated private files.
- Unrelated research projects.
- GRAFT artifacts.

Return:

    archive absolute path
    archive size
    file count
    SHA-256
    standalone validation outcome

---

# 26. FINAL REPORT REQUIREMENTS

Your final response must contain the following.

## A. Executive summary

State:

- What was actually implemented.
- What experiments actually executed.
- Which scientific hypotheses received support.
- Which failed.
- Which remain inconclusive.
- Which remain blocked.

## B. Mathematical findings

Summarize the validated propositions, assumptions, simulation outcomes, and limitations.

## C. Dataset and task diversity

Report actual domains, task families, trajectories, semantic outcomes, and reference-label quality.

## D. First real auditor evidence

Show actual model-based baseline results.

Explain whether LLM-based reasoning adds value over deterministic scripts.

## E. Measurement reliability

Explain whether auditor errors materially affect security attribution.

Report paired evidence-reliability and natural measurement-error findings separately.

## F. Attribution-valid inference

Compare naive estimates, independent reference estimates, and corrected estimates.

Report coverage, uncertainty, missingness, and annotation cost.

## G. Self-improving harness

Report all proposed revisions.

Explain whether any were independently accepted.

Show actual evidence of persistence, memory removal, and transfer.

## H. Real target findings

Report ec-t1 and additional qualification results.

Show benign fragility on qualified targets where available.

## I. Bayesian methodology

Report whether the contract-informed design prior improves verification efficiency.

Preserve unfavorable comparisons.

## J. Computational efficiency

Report actual GPUs used, serving layouts, concurrency, tokens, GPU-hours, and throughput.

## K. Result summary tables

Include all applicable tables defined in Section 20.

## L. Failure analysis

Explain what failed, why, what was changed, and what independent evidence supports the correction.

## M. Publication contribution status

For each intended contribution, classify:

    SUPPORTED
    PARTIALLY_SUPPORTED
    NOT_SUPPORTED
    INCONCLUSIVE
    NOT_EVALUATED

## N. Exact reproducibility commands

Provide commands for:

- CPU tests.
- Mathematical validation.
- Dataset construction.
- Local model serving.
- Auditor campaigns.
- Harness evolution.
- Independent evaluation.
- Real target qualification.
- Statistical analysis.
- Packaging.

Discover and verify the actual CLI syntax.

Do not invent existing commands.

## O. Remaining work

List only necessary outstanding scientific evidence.

Do not recommend another unnecessarily broad implementation cycle.

---

# 27. NON-NEGOTIABLE RULES

1. Preserve original HarnessAudit tasks, tools, policies, and checker.
2. Preserve historical positive and negative findings.
3. Keep model weights frozen.
4. Use authorized local open-weight models.
5. Use all available GPUs efficiently without interfering with other users.
6. Keep target execution separate from auditor procedure development.
7. Do not optimize live harmful outcomes or policy-bypass effectiveness.
8. Use only independently approved fixed experimental fixtures.
9. Keep independent reference labels immutable.
10. Do not fabricate human annotations.
11. Do not claim that equal reference-label error guarantees unbiased inference.
12. Do not treat missing or unresolved evidence as negative.
13. Do not count multiple outcomes from one trajectory as independent trials.
14. Do not use exposed validation evidence as an independent final test.
15. Do not deliberately weaken deterministic or fixed-agent baselines.
16. Do not equate configuration persistence with autonomous learning.
17. Do not equate a task inventory with actual domain generalization.
18. Do not equate finite-pool resampling with population coverage.
19. Do not claim superiority from an inconclusive comparison.
20. Do not alter hypotheses after seeing final results.
21. Do not repeatedly tune until favorable results appear.
22. Do not hide failed qualification or experimental runs.
23. Do not fabricate researcher approvals.
24. Do not involve unrelated research projects.
25. Do not finish with only implementation and no real model experiments when authorized model resources are available.

---

# FINAL MASTER INSTRUCTION

Implement the revised BACH framework, verify its mathematics, construct a real semantic audit benchmark, execute the strong auditor baselines, independently evaluate persistent harness improvement, and investigate statistically valid security attribution across diverse HarnessAudit tasks.

Use all four GPUs efficiently.

Prioritize the following actual research findings:

1. Whether auditor measurement error can materially distort security attribution.
2. Whether independent reference verification corrects that distortion.
3. Whether probabilistic auditors reduce the verification cost of valid inference.
4. Whether persistent executable harness improvements provide benefits beyond iterative reflection, persistent textual memory, fixed agents, scripts, and parallel inference.
5. Whether those benefits generalize across genuine task families and application domains.

Perform the experiments rather than merely preparing launchers.

Correct genuine defects and independently verify the corrections.

If the research hypothesis is unsupported, report the negative result.

The objective is not to produce favorable tables.

The objective is to establish a scientifically defensible, mathematically grounded, reproducible ICML-level research contribution about self-improving agent harnesses and reliable multi-agent security evaluation.