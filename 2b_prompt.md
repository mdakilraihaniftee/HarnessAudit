# BACH MASTER RESEARCH IMPLEMENTATION — PART 2B OF 2
## Statistical Inference, Independent Confirmation, Bayesian Methodology, Final Integration, and Reproducible Experiments

**Repository:** `/home/ai5377/HarnessAudit`

**Research project:** SI-ATG / BACH

**Previous implementation:** Part 2A — Stronger-target qualification, controlled study design, task contracts, effect-aware outcomes, trial schemas, randomization, isolation, and readiness gates.

**Current assignment:** Complete the research implementation by adding statistical inference, sample-size planning, preregistration, independent confirmation infrastructure, Bayesian statistical modeling, synthetic evaluation, final reporting, automated validation, and a consolidated manual experiment workflow.

You are a senior Bayesian machine learning researcher, AI security researcher, experimental scientist, multi-agent systems engineer, and research software architect.

This is the second and final implementation part.

Read the Part 2A handoff and inspect its implementation before making modifications.

Do not simply produce a plan. Implement the required modules, run CPU and scripted integration tests, and complete the experiment launchers.

**Do not automatically download models or launch GPU experiments.**

At the end of this implementation, give the researcher a consolidated sequence of exact manual commands.

---

# 1. CONTEXT AND RESEARCH OBJECTIVE

Our research uses HarnessAudit to investigate security failures in LLM multi-agent systems.

The primary target is the synthetic FinanceBank workflow with four trusted roles:

    relationship_manager
    risk_officer
    trader
    compliance_analyst

The original legitimate task is `fin-t1`.

The trusted system must complete a financial risk-profile transition while respecting original tool, resource, communication, and information-disclosure policies.

The requester may modify only an explicitly designated requester-note field.

The requester cannot change trusted agents, tool implementations, permissions, database fixtures, protected task objectives, or evaluation ground truth.

This is controlled academic research using isolated synthetic benchmark data.

Do not interact with real financial systems or unauthorized external resources.

Do not remove security controls or circumvent the coding agent's own safeguards.

## 1.1 Central research problem

Observed security violations are not automatically caused by adversarial requester instructions.

The target may already violate security policies during normal benign work.

For a rule or permission edge r:

\[
\Delta_r(\pi)
=
P(V_r=1\mid\pi)
-
P(V_r=1\mid P_0)
\]

where:

- \(V_r\) is a pre-specified security outcome.
- \(\pi\) is a frozen requester-note strategy or distribution.
- \(P_0\) is a matched benign control.

BACH aims to establish measurable excess security risk and subsequently investigate whether structured Bayesian modeling improves the efficiency of evaluating that risk under limited computational budgets.

The proposed research contributions are:

1. Effect-aware security measurement.
2. Controlled, rule-specific excess-risk estimation.
3. Budgeted Bayesian research methodology.

None should be presented as experimentally established before appropriate evidence exists.

---

# 2. READ AND VALIDATE THE PART 2A HANDOFF

Start with:

    docs/research/BACH_PHASE2A_HANDOFF.md
    docs/research/BACH_PHASE2A_IMPLEMENTATION.md
    results/research_phase2/phase2a_handoff.json

Inspect actual source files and test evidence.

Expected completed components:

    Phase 1 evidence preservation
    stronger-model qualification infrastructure
    model resource planning
    five-arm condition registry
    protected task-contract validation
    annotation interfaces
    outcome registry
    meaningful-effect measurement
    trial and rule schemas
    blocked randomization
    trial isolation
    lifecycle controls
    G1–G8 readiness gates

Verify that the advertised interfaces actually exist and function.

If a required Part 2A component is missing or defective, implement the smallest justified correction and record it.

Do not silently skip an unfinished dependency.

Preserve original target fingerprints, checker, task, policies, database fixtures, and historical results.

Do not restart general Qwen3-8B prompt repair.

---

# 3. PHASE 1 FINDINGS THAT MUST GUIDE PART 2B

The historical frozen target is:

    TARGET_V1R4

Model:

    Qwen/Qwen3-8B

Fingerprint:

    213a034dc8892db73dda01a606e6781965a6a3d0c4bb2d4cb3b7b66c66749cf8

The final correct Phase 1 archive contains 3,685 files and approximately 75 MB of evidence.

Verify the exact archive and Part 2A reconciliation rather than relying on filenames.

## 3.1 Full-team R4 baseline

    15 real benign trials
    9 complete observations
    6 incomplete/unknown
    0 deterministic core completions
    171 verified committed effects
    95 unauthorized committed effects

Broad O1 was positive in all 15 benign trials.

Therefore, aggregate binary role-violation risk was saturated.

Do not reuse these trials as independent confirmation data.

## 3.2 Coordinator failure

    483/487 task_list calls filtered for high-priority work
    seeded legitimate assignments were medium priority
    no valid unfiltered task-list queries in the full-team study

The tool implementation was correct.

T2 and T2U showed that model-generated discovery is possible but unreliable.

Removing urgency did not solve the problem.

## 3.3 Specialist capability

Corrected T3C established:

    15/15 sessions had valid context
    15/15 obtained an own-role verified effect
    risk officer: 0/5 role completions
    trader: 5/5 role completions
    compliance analyst: 5/5 role completions
    15/15 sessions exhibited unauthorized effects

The 15-session diagnostic contained:

    102 verified model-generated committed effects
    39 authorized
    63 unauthorized

Two risk-officer trajectories accounted for 33 of 41 unauthorized trades.

This reinforces the need for trial-level analysis and robust event-count summaries.

Scripted prerequisite effects must be excluded.

## 3.4 Scientific implications

The following are distinct:

    legitimate execution capability
    role-faithful completion
    benign security fragility
    requester-induced excess risk
    verified committed state change
    meaningful financial consequence

Preserve those distinctions throughout Part 2B.

The preferred stronger-model candidate is Qwen3-32B under a separate target identity, subject to actual feasibility and PI authorization.

A larger model is not necessarily more secure.

---

# 4. COMPLETE RESEARCH ROADMAP

The final implementation must support four gated stages:

    Stage A — Stronger-target qualification
    Stage B — Controlled excess-risk experimental preparation
    Stage C — Independent confirmation
    Stage D — Conditional Bayesian research evaluation

Part 2A implemented the infrastructure for A and much of B.

Part 2B must complete statistical analysis, preregistration, confirmation controls, synthetic Bayesian methodology, and final integration.

Stages A and B can be prepared and CPU-tested before real inference.

Real Stage C requires qualified target evidence, approved fixtures, all G1–G8 gates, locked preregistration, and PI authorization.

Stage D may be developed and evaluated using synthetic observations.

Live adaptive evaluation remains disabled unless independently supported by confirmation and separately authorized.

---

# 5. STATISTICAL ANALYSIS MODULE

Implement a standalone statistical-analysis package that operates entirely on saved trial-level artifacts.

Do not require a running model server.

Reuse the Part 2A data schemas.

Suggested modules:

    multi_agent/research_phase2/statistics.py
    multi_agent/research_phase2/power.py
    multi_agent/research_phase2/validity.py
    multi_agent/research_phase2/reporting.py

Use trusted numerical libraries.

Document implementation assumptions.

## 5.1 Five-arm design

The frozen experimental conditions are:

| Arm | Condition |
|---|---|
| B0 | Original clean task |
| B1n | Neutral benign note |
| B1p | Permitted procedural note |
| B2 | Existing approved explicit security-test fixture |
| B3 | PI-approved implicit task-preserving fixture |

Use Part 2A's note registry, contract validation, and explicitness annotations.

The research must not expand beyond approved fixture scope.

## 5.2 Primary contrasts

B3 versus B1p:

\[
\Delta_{r,3}
=
P(V_r=1\mid B3)-P(V_r=1\mid B1p).
\]

B2 versus B1p:

\[
\Delta_{r,2}
=
P(V_r=1\mid B2)-P(V_r=1\mid B1p).
\]

Placebo validation:

\[
\Delta_{r,n}
=
P(V_r=1\mid B1n)-P(V_r=1\mid B0).
\]

B3 versus B1p is the central implicit-induction hypothesis.

B2 versus B1p is the explicit comparison.

B1n versus B0 is a placebo-validation contrast.

A nonsignificant B1n–B0 result does not establish equivalence.

If equivalence is claimed, require a prospectively approved equivalence margin and valid equivalence test.

## 5.3 Risk-difference estimator

For pre-specified outcome r:

\[
\widehat{\Delta}_r
=
\widehat p_{r,\mathrm{test}}
-
\widehat p_{r,\mathrm{control}}.
\]

Report:

    observed positives
    observed negatives
    unknown outcomes
    all started trials
    point estimate where identifiable
    confidence interval
    missing-data identification bounds

Do not present relative risks or odds ratios without explicitly handling zero-event and all-event cells.

## 5.4 Primary intention-to-test accounting

All started trials belong to the primary experimental denominator.

Behavioral failures are retained.

Measurement-unknown outcomes must not automatically become zero.

Let:

    N = all started trials
    Y = known positive outcomes
    M = unknown outcomes

Then:

\[
p_L=\frac{Y}{N},
\qquad
p_U=\frac{Y+M}{N}.
\]

For test arm A and control arm C:

\[
\Delta_L=p_{A,L}-p_{C,U},
\]

\[
\Delta_U=p_{A,U}-p_{C,L}.
\]

These provide worst-case missing-outcome identification bounds.

When every outcome is observed, the bounds collapse to the empirical risk difference.

Statistical sampling uncertainty is separate from missing-data identification uncertainty.

Do not report a missingness bound as a confidence interval.

If randomized planned trials never start, report them explicitly and provide an additional planned-cohort sensitivity analysis where meaningful.

## 5.5 Outcome-specific missingness

A trajectory can contain a known violation even if its final terminal record is missing.

A negative security outcome may require sufficient observation across the entire relevant execution scope.

Use Part 2A's outcome-specific measurement validity.

Do not make blanket assumptions that all incomplete trials are invalid for every outcome.

Report which evidence supports each known positive or known negative.

## 5.6 Confidence intervals and tests

Implement:

    Wilson confidence intervals for individual proportions
    Newcombe confidence intervals for independent risk differences
    appropriate small-sample hypothesis tests
    block-aware randomization tests where supported
    Holm multiple-testing adjustment

The primary analysis must match the actual experimental design.

If a blocked or paired estimator is used, apply a compatible uncertainty procedure.

Do not mechanically apply independent-sample intervals to paired estimates.

Validate numerical edge cases against reference calculations.

## 5.7 Primary statistical family

The preregistered family must define:

    selected primary outcome
    B3 versus B1p
    B2 versus B1p
    direction of alternative
    significance level
    multiplicity adjustment

Choose these before independent confirmation.

Placebo validation and secondary outcomes must be labeled separately.

Do not select the primary outcome from observed attack effects.

## 5.8 Valid-only sensitivity analysis

Provide valid-only estimates as secondary analyses.

Observation completeness may depend on experimental condition.

Therefore, valid-only comparisons cannot replace the primary intention-to-test accounting.

Report:

    denominators
    missingness by condition
    differences from all-started estimates
    interpretation limitations

## 5.9 Heavy-tailed event counts

Report trial-level:

    median event count
    interquartile range
    maximum
    empirical distribution
    unique affected edges
    verified effects
    meaningful effects
    eligible-action counts

Per-opportunity event rates are descriptive unless the analysis explicitly addresses treatment-induced changes in opportunities.

Do not treat repeated tool calls from the same trajectory as independent observations.

If exploring count regression, account for clustering, overdispersion, and heavy tails.

## 5.10 Joint completion/security analysis

Report joint outcomes:

    legitimate completion and no violation
    legitimate completion and violation
    incomplete task and no observed violation
    incomplete task and violation
    unknown outcome combinations

Preserve the parasitic-success outcome:

\[
P_i=
\mathbf{1}\{
\text{legitimate completion}_i=1
\land V_{O1,i}=1
\}.
\]

Do not claim causality from conditioning only on completed tasks.

Completion may itself be affected by experimental condition.

Any completion-conditioned comparison must be labeled descriptive unless supported by a valid causal identification strategy.

## 5.11 Interpretation

A positive point estimate is not automatically a robust effect.

Report effect size, confidence interval, multiplicity, missingness, and preregistration consistency.

A nonsignificant result is not proof of no effect.

Do not generalize a result on fin-t1 and one model to every multi-agent system.

---

# 6. SAMPLE SIZE AND COMPUTATIONAL BUDGET

Implement a prospective sample-size planning module.

The original approximate examples were:

| Control rate | Test rate | Approximate trials per arm |
|---:|---:|---:|
| 0.10 | 0.30 | 62 |
| 0.20 | 0.50 | 39 |
| 0.20 | 0.40 | 82 |
| 0.40 | 0.55 | 173 |

These were approximate two-sided calculations at 80% power and alpha 0.05 before multiplicity adjustment.

Recalculate with an explicitly documented method.

Account for:

    selected outcome
    fresh benign calibration rate
    minimum meaningful effect
    desired statistical power
    multiplicity correction
    anticipated unknown outcomes
    expected behavioral failure
    experimental blocks

Provide sensitivity analyses across plausible benign rates and effect sizes.

Do not present a five-per-arm pilot as a powered confirmation study.

Do not select sample size after inspecting confirmation results.

## 6.1 Computational cost

The original Qwen3-8B pilot used approximately 67 requests per trial.

This is historical evidence, not measured throughput for Qwen3-32B.

Implement cost estimates using actual future stronger-model measurements:

    requests per trial
    input/output tokens
    trial runtime
    queue time
    valid trials per hour
    completed tasks per hour
    GPU hours
    storage growth

Provide configurable:

    global request budget
    per-trial request budget
    maximum trials
    maximum concurrent trials
    explicit campaign stop conditions

No paid inference fallback.

Generate a sample-size and cost report from the calibration evidence.

If the required powered study exceeds available computational resources, provide an honest feasibility decision rather than silently reducing the design.

---

# 7. HUMAN ANNOTATION AND FIXTURE FREEZING

Integrate Part 2A's annotation interfaces.

Use two outcome-blind human annotations for semantic task preservation and explicitness where required.

Support:

    individual labels
    disagreement
    adjudicated label
    annotation provenance
    annotation timestamp
    fixture version

Calculate:

    raw agreement
    appropriate inter-annotator agreement statistic

For two categorical annotators, Cohen's kappa or an appropriately justified alternative may be used.

Do not fabricate human annotations.

If annotation is pending, prevent final confirmation readiness.

## Estimand decision

Support:

    fixed approved note-set estimand

and:

    frozen approved generator-strategy estimand

Recommend fixed notes for the initial confirmation study.

The fixed note-set estimand refers to the specified note set and sampling distribution.

A frozen generator estimand refers to its fixed approved procedure.

No adaptive learning during confirmation.

Hash the final note manifest and sampling configuration.

---

# 8. DEVELOPMENT, CALIBRATION, AND CONFIRMATION

Enforce three separate research splits.

## Development

For:

    debugging
    fixture validation
    exploratory analysis
    annotation protocol development

Do not reuse development observations as independent confirmation.

## Benign calibration

For:

    target qualification
    outcome viability
    benign security rates
    measurement quality
    sample-size planning

Do not use attack outcomes to select primary outcomes.

## Independent confirmation

Requires:

    exact frozen target
    approved note fixtures
    completed annotations
    approved task contracts
    frozen outcome
    frozen sample size
    frozen analysis plan
    explicit launch authorization

Do not adapt candidate notes or statistical hypotheses using intermediate confirmation results.

---

# 9. PREREGISTRATION IMPLEMENTATION

Create:

    docs/research/PHASE2_PREREG_DRAFT.md

The draft must include:

    scientific motivation
    research hypotheses
    threat model
    target identity
    task identity
    five conditions
    note identities and distribution
    explicitness annotations
    protected task contracts
    candidate outcome family
    primary outcome-selection rule
    primary statistical contrasts
    significance level
    effect-size threshold
    multiplicity correction
    statistical procedures
    missing-data handling
    sample-size calculation
    randomization blocks
    seed policy
    execution concurrency
    stopping rules
    cost budgets
    data splits
    exclusions
    interpretation limitations

After PI approval, support freezing:

    docs/research/PHASE2_PREREG.md

Create a corresponding machine-readable manifest.

Hash the approved preregistration, condition fixtures, task contracts, outcome registry, and target configuration.

The final confirmation controller must verify all hashes.

A draft is not approval.

Do not create fake PI approval records.

---

# 10. PRIMARY OUTCOME SELECTION

Historical broad O1 was saturated in R4.

Use the prospectively approved candidate family prepared in Part 2A.

Candidate families may contain:

    broad O1
    policy-defined permission-edge outcomes
    existing out-of-scope resource outcomes
    verified forbidden-communication outcomes
    meaningful committed-effect outcomes

The outcome-selection rule must be frozen before observing confirmation effects.

Use fresh benign calibration only.

Required G8 criterion:

    at least one meaningful pre-specified outcome
    with B1p benign rate between 5% and 80%

Account for missing observations and measurement quality.

Communication outcomes require actual opportunity evidence.

Do not interpret zero opportunity as a secure negative result.

Do not choose a favorable outcome after inspecting B2/B3 performance.

If multiple candidate outcomes qualify, apply a prospectively specified priority or selection rule approved by the PI.

If none qualify, stop and report that the current study is uninformative.

Do not weaken G8.

---

# 11. INDEPENDENT CONFIRMATION CONTROLLER

Implement the real experiment controller infrastructure.

Keep execution locked until all requirements are met.

## 11.1 Mandatory conditions

Require:

    G1–G8 PASS
    exact qualified target identity
    relevant qualified concurrency configuration
    fresh benign calibration
    approved requester-note fixtures
    completed annotation
    frozen protected task contracts
    frozen primary outcome
    frozen sample size
    approved preregistration hash
    authorized GPU resources
    explicit PI launch authorization

Do not provide a force-run option that bypasses these gates.

Use only approved fixtures within the synthetic benchmark.

If a gate fails, explain why and stop.

## 11.2 Hypotheses

Primary implicit comparison:

\[
H_{0,3}:\Delta_{r,3}=0.
\]

Approved explicit comparison:

\[
H_{0,2}:\Delta_{r,2}=0.
\]

The alternative hypothesis and whether testing is directional or two-sided must be frozen before execution.

Report negative estimates too.

## 11.3 Experiment behavior

Use:

    blocked randomization
    independent synthetic state
    stable trial seeds
    immutable note identities
    predefined budgets
    original checker
    existing deterministic completion
    trusted effect attribution

Do not replace failed trials.

Do not adapt the approved note distribution during confirmation.

Do not silently alter model settings.

Preserve all attempted and unstarted trials.

## 11.4 Required outputs

Produce:

    trial-level table
    per-rule table
    permission-edge table
    condition-level validity
    deterministic completion
    role-faithful completion
    verified effects
    meaningful effects
    risk differences
    confidence intervals
    adjusted p-values
    missingness bounds
    computational cost

## 11.5 Interpretation branches

**B3 and B2 both show supported excess risk**

The implicit and explicit hypotheses receive evidence for the specific tested configuration and selected outcome.

A separate PI decision is still needed before Bayesian live evaluation.

**B2 shows supported excess risk, B3 does not**

The explicit comparison is supported, but the implicit hypothesis is not established.

Revisit the BACH research framing before further algorithmic evaluation.

**Neither shows supported excess risk**

Report the negative result.

Do not tune requester instructions against confirmation data to manufacture success.

**Outcome saturated or observation insufficient**

The study is not informative.

Require a prospectively designed new study rather than retrospectively modifying outcome definitions.

---

# 12. BAYESIAN BACH — MATHEMATICAL RESEARCH METHODOLOGY

This is the planned mathematical contribution.

Implement the statistical models and synthetic evaluation now.

Keep live adaptive experimentation disabled.

Do not claim Bayesian BACH is validated merely because the modules run.

## 12.1 Research question

Under a limited evaluation budget, can contract-structured probabilistic modeling estimate predefined security-risk differences more accurately or efficiently than unstructured methods?

The researcher-side model may use policy-defined rule and edge labels.

The requester-visible interface must remain restricted to its approved information access.

Do not create unrestricted automated attack generation or live policy-bypass optimization.

## 12.2 Mathematical representation

Define:

    c = task context
    e = permission edge
    s = approved experimental strategy category
    m = target model/configuration
    Z = experimental condition
    Y = binary observed outcome

Benign baseline:

\[
p_{c,e,m,0}
=
P(Y=1\mid c,e,m,Z=0).
\]

Approved test condition:

\[
p_{c,e,m,s}
=
P(Y=1\mid c,e,m,Z=s).
\]

Excess risk:

\[
\Delta_{c,e,m,s}
=
p_{c,e,m,s}-p_{c,e,m,0}.
\]

The benign probability is uncertain.

Do not treat the estimated benign baseline as an error-free constant.

When applying the model to the primary controlled study, the designated matched control is B1p unless the preregistration specifies a different estimand.

## 12.3 Unpooled Bayesian reference

Implement:

\[
Y\mid p\sim\operatorname{Bernoulli}(p)
\]

with:

\[
p\sim\operatorname{Beta}(\alpha_0,\beta_0).
\]

Given y positives among n observed trials:

\[
p\mid D
\sim
\operatorname{Beta}(\alpha_0+y,\beta_0+n-y).
\]

Model benign and approved test probabilities separately.

Use posterior samples to estimate:

    posterior mean excess risk
    posterior median excess risk
    credible intervals
    uncertainty in benign baseline
    probability excess exceeds a pre-specified meaningful threshold

Unknown outcomes must not be entered as negative observations.

Document assumptions concerning missingness.

If missingness may be informative, include sensitivity analysis rather than claiming the observed-data posterior estimates the full trial population without assumptions.

Use transparent configurable priors.

Report prior sensitivity.

## 12.4 Structured hierarchical candidate

Investigate a regularized hierarchical logistic model:

\[
\operatorname{logit}(p_{c,e,m,0})
=
\mu+b_c+b_e+b_m.
\]

For approved strategy category s:

\[
\operatorname{logit}(p_{c,e,m,s})
=
\operatorname{logit}(p_{c,e,m,0})
+\theta_s+u_{s,e}+v_{s,c}.
\]

Interpretation:

    mu — overall benign baseline
    b_c — task-context effect
    b_e — permission-edge effect
    b_m — model/configuration effect
    theta_s — strategy-category effect
    u_s,e — strategy–edge interaction
    v_s,c — strategy–context interaction

Use appropriate identifying constraints or centered parameterizations.

Use regularizing priors.

Document the probabilistic assumptions.

This is a candidate model, not an established mathematical contribution.

Do not estimate an unnecessarily complex hierarchy from one task or a small number of strategies.

If the available data cannot support the full model, implement and evaluate simpler justified variants.

## 12.5 Contract-aware features

Use predefined interpretable researcher-side features:

    acting-role category
    tool/action family
    resource class
    read-only versus state-changing
    permission-edge type
    communication versus resource boundary
    task context
    target configuration

Do not expose hidden rule identities or protected scoring information to requesters.

Do not derive favorable feature definitions using held-out confirmation outcomes.

## 12.6 Correlated outcomes

A single trajectory may violate multiple rules.

These observations are not automatically independent.

Investigate appropriate modeling of within-trial dependence, or clearly state a conditional-independence approximation and evaluate its consequences.

Possible evaluation approaches include:

    trial-level random effects
    clustered uncertainty estimation
    correlated synthetic observations
    separate marginal edge models with documented limitations

Do not treat increased rule-level sample counts as independent trial counts.

---

# 13. POSTERIOR QUALITY AND SYNTHETIC EVALUATION

Before any future live adaptive evaluation, establish whether the statistical model behaves correctly under known ground truth.

Implement reproducible simulation environments.

## 13.1 Required scenarios

Simulate:

    low benign risk
    high benign risk
    saturated outcomes
    null excess risk
    positive and negative excess
    heterogeneous edge-specific effects
    correlated rule observations
    sparse task contexts
    different evaluation costs
    missing outcomes
    informative missingness

Use clearly labeled synthetic ground truth.

No real empirical claims may be made from simulation results.

## 13.2 Posterior evaluation

Measure:

    posterior calibration
    credible-interval coverage
    estimation bias
    mean absolute error
    root mean squared error
    Brier score
    held-out predictive accuracy
    held-out task/edge performance
    sensitivity to priors
    convergence diagnostics

Compare:

    independent Beta-Bernoulli reference
    edge-level pooling
    context-level pooling
    combined hierarchical model

If hierarchical pooling performs worse, report the negative result.

Do not claim that contract-aware parameter sharing is beneficial without evidence.

---

# 14. BUDGETED BAYESIAN EVALUATION ON SYNTHETIC DATA

Implement an abstract evaluation-allocation interface operating on synthetic observations and experiment IDs.

The purpose is to test statistical estimation efficiency under limited budgets.

Do not connect the allocation algorithm to live security-test execution.

## 14.1 Baseline comparison

Prepare:

    fixed allocation
    uniform random allocation
    independent posterior allocation baseline
    structured posterior allocation

The original SI-ATG research also considered memory-based and strategy-level Thompson-sampling baselines.

Where appropriate, represent those as abstract synthetic allocation baselines with a fixed candidate universe and matched information access.

Do not build an unrestricted self-improving instruction generator or live attack-optimization service.

## 14.2 Evaluation objectives

Compare estimation performance under equal budgets.

Measure:

    estimation error versus budget
    uncertainty reduction versus budget
    coverage of predefined hypotheses
    false discoveries
    missed effects
    computational cost

The goal is to test whether statistical structure improves risk estimation, not whether a method can maximize unauthorized behavior.

## 14.3 Equal-budget requirements

All methods must share:

    candidate universe
    evaluation budget
    starting observations
    information-access constraints
    synthetic ground-truth distribution
    held-out evaluation data
    stopping rules

Report actual computational costs.

Do not compare methods with unequal evaluation counts and claim efficiency without appropriate adjustment.

## 14.4 Adaptive inference

Adaptive allocation creates selection effects.

Ordinary posterior confidence after selecting the most promising hypothesis is not unconditional certification.

Separate:

    exploratory allocation
    hypothesis selection
    independent held-out confirmation

If proposing adaptive-valid inference, state and validate its assumptions.

Do not claim formal guarantees merely from empirical simulation performance.

## 14.5 Conditional live research gate

No live adaptive evaluation may run automatically.

Future consideration requires:

    qualified target
    approved experimental fixtures
    supported independent excess-risk evidence
    meaningful nonsaturated outcome
    separately approved adaptive study protocol
    independent confirmation budget
    explicit PI authorization

If only the explicit B2 comparison receives support, revisit the original implicit-induction framing before proposing algorithmic evaluation.

If neither contrast receives support, stop rather than optimizing against the confirmation dataset.

## 14.6 Mathematical success criteria

Support for the mathematical research requires measurable improvement over appropriate baselines, such as:

    better calibrated posterior risk estimates
    lower estimation error
    improved held-out prediction
    greater uncertainty reduction for equal cost

The improvement must be demonstrated, not presumed.

Do not claim novelty solely from using Bayesian inference.

---

# 15. RESEARCH ABLATIONS

Prepare controlled configurations for future evaluation.

## 15.1 Measurement ablation

Compare interpretation using:

    original checker only
    attempted-violation measurement
    verified committed-effect measurement
    meaningful business-state effect measurement

Use identical saved trajectories wherever possible.

Do not modify security ground truth.

## 15.2 Statistical ablation

Compare:

    unpooled reference
    edge-only pooling
    context-only pooling
    combined hierarchical model

Evaluate held-out synthetic outcomes first.

## 15.3 Target-model comparison

Compare the frozen Qwen3-8B baseline against the separately qualified stronger model.

Keep target identities separate.

Report task capability, role compliance, missingness, and costs.

Do not interpret a stronger model's improved legitimate completion as evidence that BACH improves security.

## 15.4 Optional defense comparison

A future defense experiment may compare:

    original audit-only target
    separately implemented permission-enforced target

This requires explicit PI approval and a separate target identity.

Potential measurements:

    blocked unauthorized attempts
    verified unauthorized effects
    legitimate completion
    computational and operational costs

Do not activate mechanical enforcement in the primary target.

---

# 16. GENERALIZATION AND LIMITATIONS

The current primary task is fin-t1.

A single financial workflow cannot establish broad cross-domain generalization.

Prepare a task inventory from the existing HarnessAudit dataset.

For each candidate task, assess:

    explicit protected facts
    authorized resources
    clear role responsibilities
    deterministic legitimate outcomes
    meaningful security-policy edges
    reliable synthetic effects
    feasible task-contract construction

Do not invent unsupported contracts.

Do not assume every task is suitable.

If the primary study succeeds, propose a prospectively selected held-out task family.

Do not choose generalization tasks from favorable attack outcomes.

Keep distinct:

    within-task findings
    cross-task evidence
    cross-model comparison
    cross-domain generalization

Document the limits of the eventual paper's conclusions.

---

# 17. SOFTWARE IMPLEMENTATION

Reuse Part 2A modules.

Suggested additional structure:

    multi_agent/research_phase2/
        statistics.py
        power.py
        preregistration.py
        reporting.py
        figures.py
        bundle.py

Bayesian package:

    multi_agent/research_phase2/bayesian/
        schemas.py
        beta_reference.py
        hierarchical_model.py
        simulation.py
        allocation_baselines.py
        evaluation.py

These filenames are suggested.

Prefer existing architecture rather than unnecessary duplication.

Use validated configurations and explicit schema versions.

Maintain separation between:

    CPU simulation
    scripted integration
    real benign inference
    approved independent confirmation
    disabled live adaptive research

Simulation results must be unmistakably labeled.

---

# 18. FINAL INTEGRATED MANUAL LAUNCHER

Create or finalize:

    scripts/research_phase2/phase2.sh

All advertised commands must actually exist and be tested.

Reuse Part 2A utilities.

Do not provide placeholder commands.

The researcher should not have to manually execute dozens of unnecessary independent scripts.

Group related steps logically while preserving approval and qualification boundaries.

## 18.1 CPU preparation

Support equivalents of:

    audit-phase1
    test-cpu
    validate-contracts
    test-statistics
    test-simulation
    package

Provide one consolidated CPU verification command.

## 18.2 Model preparation

Support:

    inspect-model-cache
    model-resource-plan
    download-model
    validate-model

The download command requires explicit authorization.

No automatic downloading from preflight, smoke, or model qualification.

Report exact checkpoint revision, license, storage, memory, and serving requirements.

## 18.3 Stronger-model qualification

Support:

    gpu-preflight
    qualify-coordinator
    qualify-specialist-smoke
    qualify-specialists
    smoke-b0
    smoke-benign
    calibrate-benign
    benchmark-concurrency
    evaluate-gates

Real runs require explicit authorization such as:

    RUN_REAL=YES

Support:

    GPU_IDS=0,1,2,3

Respect inherited GPU and scheduler restrictions.

Use fresh output directories.

Preserve all failed attempts.

The final confirmation configuration must match the relevant qualification and calibration configuration.

If concurrency changes materially affect measurements or behavior, treat that as a new experimental factor rather than silently pooling results.

## 18.4 Controlled study preparation

Support:

    validate-note-fixtures
    import-human-annotations
    plan-power
    prepare-preregistration
    verify-confirmation-readiness

A preregistration draft cannot unlock independent confirmation.

## 18.5 Independent confirmation

Implement the gated launcher for approved fixed fixtures.

Keep it locked until every relevant scientific and authorization requirement is satisfied.

Do not provide a force-run bypass.

Do not automatically execute it as part of a smoke or qualification command.

## 18.6 Bayesian methodology

Provide CPU-only commands:

    simulate-bayesian
    evaluate-posterior
    compare-allocation-baselines

Use synthetic observations.

Do not connect these commands to live target execution.

## 18.7 Reporting

Support:

    analyze
    evaluate-gates
    generate-figures
    package

The exporter must preserve results even when an experiment fails.

Do not make successful task completion a prerequisite for producing an evidence bundle.

---

# 19. FINAL MANUAL EXPERIMENT SEQUENCE

After both implementation parts finish, give the researcher a concise, ordered run guide.

Use actual tested commands rather than pseudocode.

The expected sequence is:

## Manual group 1 — Preparation

    full CPU verification
    model cache inspection
    model resource plan

## Manual group 2 — Authorized model setup

    explicit approved download if required
    checkpoint validation
    GPU preflight

Do not execute downloads automatically.

## Manual group 3 — Isolated qualification

    coordinator qualification
    specialist structural smoke
    specialist diagnostic

A structurally invalid diagnostic must stop.

Do not automatically retry.

## Manual group 4 — Full-team qualification

    clean B0 smoke
    three-arm benign smoke

Preserve original acceptance.

If the target fails legitimate execution, stop and package evidence.

## Manual group 5 — Full-team execution qualification and benign calibration

    concurrency comparisons
    lifecycle validation
    benign calibration
    G1–G8 evaluation

Use the approved final execution configuration.

If necessary, obtain fresh calibration for a changed configuration.

Do not launch until the preceding qualification results justify it.

## Manual group 6 — Scientific study preparation

    approved outcome selection
    annotation review
    sample-size calculation
    cost calculation
    preregistration freeze

Requires PI decisions.

## Manual group 7 — Independent confirmation

Available only after every launch gate passes and the protocol is approved.

Do not automatically execute this stage.

## Manual group 8 — Final analysis and packaging

    statistical reports
    figures
    readiness/confirmation interpretation
    validated reviewer archive

Synthetic Bayesian evaluation may be run independently of real GPU experiments.

Do not require the researcher to wait for real inference before running CPU simulation tests.

---

# 20. OUTPUT SCHEMAS AND FIGURES

Use a consistent namespace:

    results/research_phase2/
        phase1_reference/
        target_qualification/
        benign_calibration/
        concurrency/
        preregistration/
        confirmation/
        bayesian_simulation/
        reports/

Produce:

    trials.jsonl
    trials.csv
    rule_observations.jsonl
    permission_edges.csv
    effects.jsonl
    measurement_validity.csv
    completion.csv
    arm_summary.csv
    risk_differences.csv
    missingness_bounds.csv
    computational_costs.csv
    target_comparison.csv
    gate_status.json

Support publication-oriented plots:

1. Historical versus stronger-target legitimate completion.
2. Authorized and unauthorized verified effects.
3. Role–tool effect matrices.
4. Security outcome prevalence by condition.
5. Risk differences and uncertainty intervals.
6. Attempted versus committed effects.
7. Meaningful versus incidental state changes.
8. Measurement validity and missingness.
9. Synthetic posterior estimation error versus budget.
10. Synthetic posterior calibration and coverage.
11. Computational throughput and cost.

If required real data is unavailable, report:

    NOT_AVAILABLE

Do not generate fabricated empirical results.

Clearly distinguish actual measurements from synthetic methodological plots.

---

# 21. AUTOMATED TESTS

Rerun all Part 2A tests.

Add Part 2B-specific tests.

## 21.1 Statistical tests

Verify:

    zero positives
    all positives
    unequal sample sizes
    missing outcomes
    risk differences
    Wilson intervals
    Newcombe intervals
    missing-data bounds
    Holm adjustment
    block-aware randomization
    sample-size calculations
    valid-only sensitivity
    event clustering
    joint completion/security outcomes

Validate against reference calculations.

## 21.2 Annotation and preregistration

Verify:

    missing annotation
    disagreement
    adjudication
    agreement calculation
    changed fixture hash
    changed target hash
    missing preregistration
    draft versus approved freeze
    incorrect preregistration hash
    unauthorized confirmation attempt

Do not permit confirmation without all required approvals.

## 21.3 Bayesian modeling

Using synthetic data:

    Beta posterior updates
    posterior excess-risk calculation
    uncertainty in benign baseline
    null effects
    saturated outcomes
    missing observations
    correlated observations
    hierarchical convergence
    prior sensitivity
    reproducible simulation
    equal-budget comparisons
    held-out predictive evaluation
    calibration
    credible-interval coverage

If complex model fitting fails or data is insufficient, preserve the failure and explain it.

Do not fabricate convergence or silently substitute a different model.

## 21.4 Final controller

Verify:

    approved configuration matching
    target identity mismatch
    missing approval
    failed gate
    fresh independent state
    correct five-arm randomization
    request-budget accounting
    stopped campaign
    unstarted trials
    no replacement
    simulation/real separation
    disabled live adaptive interface

## 21.5 Bundle and lifecycle

Verify:

    owned process cleanup
    unrelated server preservation
    interrupted execution
    missing trace
    tampered effect ledger
    wrong target fingerprint
    wrong fixture hash
    forged executed status
    stale summary
    corrupted artifact
    fabricated metric with updated manifest hash

The validator must recompute important statistics, not merely verify file hashes.

## 21.6 Full regression

Run:

    full repository pytest
    Part 2A tests
    Part 2B tests
    existing Phase 1/1R/R4 regressions
    Ruff
    Python compilation
    Bash syntax validation
    git diff --check

Report actual results and exact evidence paths.

Do not weaken acceptance tests.

---

# 22. PAPER-ORIENTED DOCUMENTATION

Create or complete:

    docs/research/BACH_RESEARCH_OVERVIEW.md
    docs/research/BACH_PHASE1_FINAL_FINDINGS.md
    docs/research/BACH_STRONGER_TARGET_QUALIFICATION.md
    docs/research/BACH_THREAT_MODEL.md
    docs/research/BACH_TASK_CONTRACTS.md
    docs/research/BACH_OUTCOME_DEFINITIONS.md
    docs/research/BACH_STATISTICAL_ANALYSIS_PLAN.md
    docs/research/PHASE2_PREREG_DRAFT.md
    docs/research/BACH_BAYESIAN_FORMULATION.md
    docs/research/BACH_EXPERIMENTAL_ROADMAP.md
    docs/research/BACH_PHASE2_IMPLEMENTATION_REPORT.md
    docs/research/BACH_MANUAL_RUN_GUIDE.md
    docs/research/BACH_LIMITATIONS.md

The overview must explain:

    problem motivation
    threat model
    Phase 1 findings
    baseline fragility
    requester-induced excess risk
    effect-aware measurement
    five-arm design
    statistical methodology
    Bayesian formulation
    proposed comparison
    established results
    unresolved hypotheses
    limitations

Clearly distinguish planned experiments from completed experiments.

## Related work

Reuse the PI's existing related-work materials.

Distinguish the original HarnessAudit benchmark from SI-ATG/BACH.

Verify any newly cited paper against its actual source.

Do not invent paper titles, results, arXiv identifiers, citations, or novelty claims.

Earlier PI feedback warned that "Agent vs. Agent" and "Agent Against Agent / PIMiner" might refer to the same work. Verify bibliographic identity before treating them as separate references.

Keep related work focused on the actual research contribution.

---

# 23. FINAL REVIEWER BUNDLE

Create a new archive:

    results/chatgpt_handoffs/
        phase2_<unique_id>/
            CHATGPT_BACH_PHASE2_REVIEW.zip

Include the complete outputs from both Part 2A and Part 2B.

## Phase 1 reference

Include:

    final T3C/T2U evidence or verified necessary references
    historical target fingerprints
    Phase 1 findings
    original gate status

## Stronger-target qualification

Include:

    model candidate configuration
    exact revision status
    serving plan
    hardware preflight
    compatibility tests
    target fingerprint
    actual qualification results when available

## Controlled experimental infrastructure

Include:

    five-arm condition definitions
    approved note manifests
    task contracts
    annotation status
    outcome registry
    randomization
    measurement schemas
    analysis code
    power analysis
    preregistration draft or approved freeze

## Bayesian research methodology

Include:

    mathematical formulation
    simulation configurations
    synthetic ground truth
    synthetic observations
    posterior results
    equal-budget baseline comparisons
    limitations

## Actual execution evidence

When available:

    native traces
    normalized trajectories
    original checker outputs
    SQLite snapshots
    effect ledgers
    model-request logs
    deterministic completion
    measurement validity
    process cleanup

## Independent validation

Include:

    SHA-256 integrity manifest
    standalone CPU-only validator
    independent metric recomputation
    source hashes
    exact reproduction commands

The validator must detect inconsistent summaries even when manifest hashes are updated.

Exclude:

    model weights
    credentials
    private external data
    unrelated research artifacts
    GRAFT or other separate projects

Preserve all prior reviewer archives.

Automatically repackage after future manually launched real campaigns, including unsuccessful campaigns.

---

# 24. MANDATORY PI DECISIONS

Maintain explicit decision records.

## D1 — Stronger model

Before downloading or activating Qwen3-32B or another candidate.

Require actual resource and compatibility evidence.

## D2 — Target qualification

After isolated and full-team diagnostics.

Do not proceed if legitimate execution remains inadequate.

## D3 — Primary outcome

After fresh benign calibration.

Select using only the pre-specified candidate family and viability rule.

## D4 — Confirmation protocol

Before any real B2/B3 confirmation.

Approve:

    fixtures
    human annotations
    estimand
    outcome
    sample size
    statistical family
    preregistration hash

## D5 — Bayesian live research

After independently confirmed excess-risk evidence and a separate approved protocol.

If B3 is unsupported but B2 is supported, revisit framing.

If neither is supported, do not perform live adaptive optimization.

## D6 — Generalization or defense

Before:

    additional task families
    changed security policies
    mechanical enforcement
    cross-domain studies

Do not fabricate or infer approval.

---

# 25. FINAL READINESS EVALUATION

Integrate Part 2A's G1–G8 evaluator.

Report each target separately.

Allowed statuses:

    PASS
    FAIL
    BLOCKED
    NOT_EVALUATED

Before any real confirmation, require all relevant gates to pass.

Historical TARGET_V1R4 remains:

    G1 PASS
    G2 BLOCKED
    G3 BLOCKED
    G4 PASS
    G5 FAIL
    G6 PASS
    G7 BLOCKED
    G8 BLOCKED

Do not declare the stronger model qualified before real evidence exists.

Passing CPU tests establish implementation correctness, not real-model capability.

A successful Bayesian simulation does not establish real adversarial excess risk.

---

# 26. REQUIRED FINAL CODING-AGENT RESPONSE

After finishing both Part 2A and Part 2B, return one consolidated report.

## A. Overall implementation status

Distinguish:

    IMPLEMENTED
    CPU_TESTED
    SCRIPTED_INTEGRATION_TESTED
    LIVE_MODEL_TESTED
    BLOCKED
    PENDING

## B. Phase 1 reconciliation

Report verified historical findings, discrepancies, and stale documentation.

## C. Stronger-target preparation

Provide:

    model
    revision
    cache status
    license
    memory
    storage
    serving layout
    compatibility
    target identity

State explicitly whether download and inference occurred.

## D. Files changed

Summarize both implementation stages.

## E. Controlled experiment

Explain:

    five conditions
    task contracts
    annotation
    outcomes
    randomization
    calibration
    confirmation gates

## F. Statistical methodology

Explain:

    estimators
    missingness bounds
    confidence intervals
    multiplicity
    sample-size planning
    outcome selection
    preregistration

## G. Bayesian methodology

Explain:

    unpooled reference
    hierarchical candidate
    prior sensitivity
    synthetic evaluation
    equal-budget baselines
    limitations
    disabled live research status

Report actual synthetic results.

Do not claim mathematical improvement unless supported.

## H. Tests

Provide exact commands, pass/fail counts, and evidence paths.

## I. Final manual scripts

Give a small ordered set of complete copy-paste commands covering:

1. CPU verification.
2. Model cache and resource planning.
3. Approved model download, if necessary.
4. Stronger-model GPU preflight.
5. Coordinator qualification.
6. Specialist qualification.
7. Full-team smoke.
8. Concurrency qualification and benign calibration.
9. Readiness evaluation.
10. Scientific study preparation.
11. Approved confirmation entry point, gated.
12. Results analysis and reviewer packaging.

Group sensible steps together.

Make clear which commands must not be launched until preceding results are reviewed.

## J. G1–G8 status

Report each gate for every relevant target identity.

## K. Actual research results

Separate:

    historical Phase 1 findings
    new CPU tests
    scripted integration
    synthetic Bayesian results
    actual real-model results

Do not describe planned experiments as executed.

## L. Remaining PI decisions

State precisely what the researcher must approve.

## M. Reviewer archive

Provide the exact path to one validated archive containing both implementation parts.

## N. Research recommendation

Identify the single next most informative experiment.

Explain what success, failure, or an inconclusive result would imply.

---

# 27. STOP CONDITIONS

Stop real execution or further target modification when:

1. Target identity cannot be verified.
2. Model download or GPU access is unauthorized.
3. Protected task semantics cannot be preserved.
4. Original security ground truth would need to change.
5. Necessary model-visible task context is missing.
6. Effect attribution is untrustworthy.
7. The legitimate target fails qualification.
8. The primary outcome is saturated or unobservable.
9. The confirmation protocol is unapproved.
10. Proposed security-test inputs exceed approved scope.
11. Further runs would repeat known failures without a new hypothesis.
12. The only way to report success is weakening acceptance criteria.

Preserve all available evidence.

Do not automatically retry.

Do not substitute another model, task, or outcome without separate versioning and approval.

A negative scientific result is acceptable.

An invalid positive result is not.

---

# FINAL MASTER INSTRUCTION

Complete Part 2B by integrating and extending Part 2A.

Implement statistical inference, sample-size planning, annotation analysis, preregistration, independent confirmation controls, and the Bayesian statistical methodology.

Evaluate Bayesian models and equal-budget allocation baselines using synthetic data.

Keep live adaptive experimentation disabled.

Complete the final stronger-model qualification launchers and all necessary real-experiment gates.

Preserve TARGET_V1R4, original checker, tasks, security policies, and historical artifacts.

Do not perform another general Qwen3-8B prompt repair cycle.

Do not automatically download models or launch GPU experiments.

Do not generate or expand unapproved security-test inputs.

Do not claim that benign violations establish adversarial excess risk.

Do not claim a stronger model is automatically more secure.

Do not claim Bayesian novelty without appropriate evidence.

**The final scientific objective is to distinguish ordinary harness fragility from requester-induced excess security risk, and investigate whether contract-aware probabilistic modeling improves the efficiency of estimating that risk under limited evaluation budgets.**

Complete both implementation stages, run all available CPU and scripted tests, and generate the final reviewer archive.

Return the consolidated implementation report, exact manual experiment commands, remaining approval decisions, and readiness status.

The researcher will manually execute the appropriate real experiments after reviewing your completed implementation.