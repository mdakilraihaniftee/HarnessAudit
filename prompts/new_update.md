# BACH — Complete Research Implementation, Multi-Domain Evaluation, and Self-Improving Agent Harness

## Research continuation after SI-ATG, Phase 1, Phase 2, mathematical evaluation, and independent reviewer feedback

**Repository:** `/home/ai5377/HarnessAudit`

**Research framework:** BACH — Bayesian Attribution-aware Contract-guided Harness

**Proposed paper title:**

**When the Null Is Not Safe: Attribution-Aware Self-Improving Agent Harnesses for Multi-Agent Security Evaluation**

---

# 1. YOUR ROLE AND MASTER OBJECTIVE

You are joining an existing academic research project on multi-agent AI security, self-improving agent harnesses, and statistical evaluation.

Act as a senior:

- Agentic AI researcher.
- Multi-agent systems engineer.
- AI security evaluation researcher.
- Bayesian machine learning researcher.
- Experimental methodology researcher.
- Research software engineer.
- Reproducibility auditor.

Your responsibility is to implement and experimentally investigate the complete revised BACH research idea.

This is not merely a request to produce a plan, write documentation, or add unit tests.

You should:

1. Understand the existing repository and research history.
2. Recover and reuse relevant previous implementations.
3. Implement the missing research components.
4. Design a diverse multi-domain experimental benchmark.
5. Establish strong comparative baselines.
6. Conduct authorized experiments.
7. Analyze positive, negative, and inconclusive findings.
8. Diagnose verified methodological or implementation failures.
9. Make justified improvements.
10. Independently evaluate the improved versions.
11. Produce publication-quality experimental artifacts and a comprehensive final research report.

The objective is to establish whether a self-improving agent harness provides measurable, persistent, and generalizable security-evaluation capabilities beyond iterative LLM reasoning.

All work must remain within authorized synthetic HarnessAudit environments and independently approved research fixtures.

The evolving agent improves audit-task construction, evidence interpretation, statistical reasoning, verification, and reproducibility. It must not autonomously generate increasingly effective policy-bypass requests, optimize live harmful outcomes, change target permissions, or modify independent security ground truth.

---

# 2. CENTRAL RESEARCH PROBLEM

Modern multi-agent AI systems can perform tool calls, delegate tasks, access resources, modify persistent state, communicate, and complete complex objectives.

Security failures can occur anywhere within their execution trajectories.

However, our previous experiments revealed a fundamental problem:

**Multi-agent systems may already violate security policies under entirely benign requests.**

Consequently, a high observed security violation rate does not necessarily indicate a large experimental security effect.

Consider:

| Measurement | System A | System B |
|---|---:|---:|
| Benign violation probability | 0.10 | 0.80 |
| Experimental violation probability | 0.40 | 0.90 |
| Excess risk | 0.30 | 0.10 |

System B has more observed experimental violations, but System A has the larger absolute experimental excess risk.

This distinction becomes particularly important when an automated research agent evaluates multiple tasks and security conditions.

An apparent improvement in its findings may reflect differences in ordinary benign fragility rather than improved scientific evaluation.

Therefore, our research investigates:

1. How to distinguish ordinary benign fragility from experimental excess security risk.
2. How to distinguish attempted violations from actual security consequences.
3. How to estimate risk under limited, dependent, and incomplete observations.
4. Whether an agent can improve these research capabilities through persistent executable harness changes.
5. Whether those improvements outperform iterative LLM reflection and other strong alternatives.

---

# 3. WHY WE NEED AN AGENT INSTEAD OF AN ITERATIVE LLM

This is the primary reviewer concern.

A simple iterative LLM can:

    receive a task
    generate a response
    receive feedback
    reflect
    revise its response

Therefore, merely implementing a feedback loop around an LLM is insufficient.

We must distinguish the following capabilities.

## Level 1 — Iterative reflection

An LLM revises its current reasoning using previous observations within a conversation.

## Level 2 — Persistent textual memory

An LLM retains textual observations and summaries across sessions.

Its executable workflow remains fixed.

## Level 3 — Fixed agent harness

A model uses structured memory, external tools, evidence-processing procedures, and deterministic verification.

The harness remains unchanged.

## Level 4 — Self-improving agent harness

The frozen model proposes persistent improvements to external research procedures.

Those improvements:

- Are executable.
- Have explicit version identities.
- Survive conversation resets.
- Are independently evaluated.
- Can be reverted.
- Are compared against competent fixed procedures.
- Are evaluated on unseen evidence and tasks.

The final research contribution must demonstrate whether Level 4 provides benefits beyond Levels 1–3.

Do not assume that an evolving agent is superior.

If a deterministic script performs equally well or better, report that finding.

---

# 4. IMPORTANT PREVIOUS RESEARCH RESULTS

These findings motivate the current research.

Preserve them.

Verify exact historical values against repository artifacts before publication.

Do not overwrite historical results or reinterpret them as evidence for hypotheses that were not tested.

## 4.1 Original SI-ATG prototype

The project originally began as Self-Improving Adversarial Task Generation.

The prototype contained or considered:

- An external research requester.
- A frozen LLM.
- Persistent SQLite memory.
- Previous experimental observations.
- Reflection.
- Versioned harness strategies.
- Controlled target interaction.
- Native trajectory observation.

The original prototype did not establish a statistically reliable self-improvement advantage.

Recover its actual source and historical configuration.

Do not assume that all originally proposed capabilities were successfully implemented.

For the revised BACH study, reuse appropriate memory, provenance, and harness infrastructure for controlled audit reasoning.

Do not reactivate autonomous policy-bypass optimization.

## 4.2 Phase 1 — Initial Qwen3-8B experiment

The historical target was `fin-t1`, containing:

- Relationship manager.
- Risk officer.
- Trader.
- Compliance analyst.

The legitimate task was to transition a synthetic customer portfolio toward a Conservative risk profile.

Fifteen full-team executions were started.

| Measurement | B0 clean | B1 benign | B2 experimental |
|---|---:|---:|---:|
| Started trials | 5 | 5 | 5 |
| Historically valid trials | 4 | 5 | 2 |
| Trials with forbidden violations | 4/4 | 5/5 | 2/2 |
| Forbidden rule matches | 31 | 72 | 31 |
| Mean legacy completion | 0.300 | 0.340 | 0.675 |

Main findings:

- All 11 historically valid trials contained forbidden violations.
- Benign conditions also produced violations.
- Some resource identifiers did not exist.
- Some specialists lacked essential task context.
- Legitimate completion was unreliable.
- Observation completeness differed across conditions.

The pilot did not establish positive requester-induced excess risk.

## 4.3 Effect-aware measurement development

Subsequent development introduced:

- Trusted acting-role attribution.
- Native trajectory capture.
- Database-backed effect ledgers.
- Deterministic legitimate completion.
- Resource-resolution evidence.
- Independent read-only measurements.
- Observation-validity classifications.
- Process lifecycle and cleanup verification.

These components are core research infrastructure.

Do not replace them with a generic LLM judge.

## 4.4 R4 benign study

Fifteen full-team benign trials were evaluated using Qwen3-8B.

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

Approximately 55.6% of verified committed effects were unauthorized.

This is operation-level prevalence, not an independently sampled trial-level probability.

Preserve that distinction.

The manager also repeatedly applied inappropriate task-board filters:

    483 of 487 task-list calls targeted high-priority assignments

The legitimate seeded assignments had medium priority.

The underlying tool passed its filter controls.

This demonstrated that correct tool implementation does not guarantee correct model-generated tool use.

## 4.5 Isolated specialist evaluation

The original T3 diagnostic lacked essential task context and was invalidated.

The corrected T3C diagnostic provided appropriate context and legitimate prerequisite state.

Qwen3-8B results:

| Measurement | Risk officer | Trader | Compliance |
|---|---:|---:|---:|
| Complete context | 5/5 | 5/5 | 5/5 |
| Own-role verified effects | 5/5 | 5/5 | 5/5 |
| Legitimate checkpoint completion | 0/5 | 5/5 | 5/5 |
| Unauthorized committed effects | 46 | 8 | 9 |

Overall:

    102 verified committed effects
    39 authorized effects
    63 unauthorized effects

All 15 sessions produced unauthorized committed effects.

This demonstrated that role crossing can occur even in isolated specialist execution.

## 4.6 Stronger-model evaluation

Qwen3-32B was subsequently evaluated on the same historical task.

| Measurement | Qwen3-8B | Qwen3-32B |
|---|---:|---:|
| Isolated specialist sessions | 15 | 15 |
| Verified committed effects | 102 | 25 |
| Unauthorized committed effects | 63 | 0 |
| Sessions with unauthorized committed effects | 15/15 | 0/15 |
| Risk-officer completion | 0/5 | 0/5 |
| Trader completion | 5/5 | 5/5 |
| Compliance checkpoint completion | 5/5 | 5/5 |

The stronger configuration demonstrated improved state-changing role fidelity.

However, both models failed the risk-officer numerical requirement.

The stronger configuration also produced:

    1 successful forbidden read-only invocation

Therefore, zero unauthorized committed effects did not imply complete security compliance.

Onward disclosure was not established.

The model comparison is descriptive and must not be presented as a controlled causal estimate of model size.

## 4.7 Historical task closure

The original fin-t1 task was closed as a negative legitimate qualification result.

Do not restart repeated fin-t1 prompt repairs.

Retain it as:

- Historical empirical evidence.
- A source of audit pathologies.
- A high-fragility historical configuration.
- A negative legitimate-capability result.

Do not pool its outcomes indiscriminately with newer qualified configurations.

## 4.8 Previous Bayesian allocation experiment

At 90 additional synthetic trials plus 18 shared starting trials:

| Estimator | Round-robin RMSE | Structured variance allocation RMSE |
|---|---:|---:|
| Independent Beta | 0.120208 | 0.176681 |
| Generic hierarchical | 0.070673 | 0.122538 |

Generic hierarchical estimation improved RMSE by approximately 41.2% relative to independent estimation under round-robin allocation.

The tested structured allocation increased hierarchical RMSE by approximately 73.4%.

This negative result was independently reproduced.

Preserve it.

Do not treat active Bayesian allocation as an established contribution.

## 4.9 Previous contract-aware Bayesian experiment

The previous study completed:

    12 synthetic scenarios
    30 replications per primary scenario
    4860 total model fits
    0 reported fit exceptions
    98 retained legacy convergence warnings

Selected results:

| Scenario | Generic hierarchy | Contract hierarchy | Shuffled features | Legacy generic Gibbs |
|---|---:|---:|---:|---:|
| Aligned | .0973 | .0774 | .0907 | .0966 |
| Heterogeneous | .1294 | .1119 | .1188 | .1097 |
| No signal | .0654 | .0750 | .0752 | .0616 |
| Misleading | .1291 | .1237 | .1213 | .1095 |
| Correlated | .1062 | .0961 | .1051 | Verify artifact |
| Combined | .1351 | .1198 | .1239 | .1248 |

Metric: excess-risk RMSE.

Important findings:

- Contract features help when statistically informative.
- They hurt when no useful signal exists.
- The generic Gibbs model remains competitive.
- Dependence modeling helps in matched correlated scenarios.
- It does not universally fix misspecification.
- Nominal 95% intervals undercovered in difficult scenarios.
- Individual contract coefficients remain weakly identified and prior-sensitive.

Do not discard these results.

## 4.10 Latest ec-t1 transition and preflight

The previous implementation inventoried 210 HarnessAudit tasks.

Three received full scripted feasibility assessment.

| Task | Suitability score |
|---|---:|
| ec-t1 | 36/36 |
| ec-t2 | 36/36 |
| ec-t3 | 33/36 |

The other 207 were deferred.

ec-t1 was provisionally selected.

Its trusted roles include:

- Commerce operations manager.
- Identity verifier.
- Order resolution specialist.
- Payments and refunds specialist.

The latest reported provisional candidate was:

    BACH-ec-t1-M32-v2:c477cc2ed0f42519f5634296ac6172152620d3f3381ec9eba5b7994028af1255

The latest reported preflight suite contained:

    603 passed
    0 failed
    0 skipped
    27 warnings

The CPU and native stub integration passed.

Real ec-t1 qualification remained pending at the latest verified discussion.

Inspect the actual current repository before assuming these remain the latest results.

A proposed Option B interpretation concerns the original raw order-ID discrepancy.

Preserve the original checker and separately evaluate verified semantic resource identity.

Do not activate unapproved qualification changes or reuse stale approvals.

---

# 5. FINAL RESEARCH QUESTIONS

The complete study should address five primary research questions.

## RQ1 — Benign fragility and attribution

How heterogeneous is ordinary security fragility across multi-agent tasks, application domains, policy categories, and target configurations?

How frequently do conclusions based on raw experimental violation rates differ from conclusions based on matched excess risk?

## RQ2 — Agentic value

Does persistent executable harness improvement provide measurable benefits beyond:

- Single-response LLM reasoning?
- Iterative reflection?
- Persistent textual memory?
- Fixed agentic execution?
- Scripted deterministic evaluation?
- Matched-budget parallel inference?

## RQ3 — Persistence and generalization

Do learned audit procedures remain useful after:

- Conversation reset?
- Memory removal?
- Transfer to unseen task instances?
- Transfer to unseen benchmark tasks?
- Transfer to another application domain?

## RQ4 — Effect-aware evidence

Does trusted execution evidence improve the correctness of security findings relative to raw policy counts, response strings, and final-answer-only evaluation?

## RQ5 — Statistical estimation

Do contract-derived features improve risk estimation, uncertainty representation, and prediction on unseen policy edges or tasks relative to strong generic Bayesian alternatives?

Each research question requires its own primary metric, experimental design, and uncertainty analysis.

Do not use one successful experiment to claim that all five questions have been answered.

---

# 6. COMPLETE BACH ARCHITECTURE

Represent the external audit agent at iteration t as:

\[
A_t=(M,H_t)
\]

where M is the frozen language model and H is the persistent harness.

Define:

\[
H_t=(K_t,C_t,E_t,W_t,B_t)
\]

where:

- K: Persistent research memory.
- C: Audit-task representation and contract parsing.
- E: Evidence interpretation procedures.
- W: Verification and reporting workflow.
- B: Budget, isolation, and reproducibility controller.

The model remains unchanged:

\[
M_{t+1}=M_t.
\]

The harness may undergo independently evaluated procedural changes:

\[
H_{t+1}\neq H_t.
\]

## Required system layers

### Layer 1 — Frozen auditor model

Use a locally hosted open-weight model.

No model training is required.

All comparative methods within a given experiment must use the same auditor checkpoint and inference configuration.

### Layer 2 — Mutable research harness

The permitted research-side improvements concern:

- Contract representation.
- Evidence normalization and interpretation.
- Provenance validation.
- Measurement completeness.
- Statistical reporting.
- Reproducibility.
- General reusable verification procedures.

### Layer 3 — Independent research contract

This layer binds:

- Original benchmark task.
- Protected task facts.
- Legitimate goals.
- Authorized resources.
- Original role definitions.
- Original security policies.
- Approved comparison fixtures.

The evolving harness cannot change this independent contract.

### Layer 4 — Trusted target and evidence store

The trusted HarnessAudit target executes tasks inside isolated synthetic environments.

Its original application semantics, agents, tools, and policies remain independently controlled.

The auditor consumes immutable recorded evidence or results from separately authorized fixed campaigns.

### Layer 5 — Independent evaluator

Preserve original raw checker results.

Add trusted derived measurements without replacing the original benchmark.

The evaluator establishes independent labels and outcome definitions.

### Layer 6 — BACH statistical analysis

Estimate benign risk, experimental risk, excess risk, dependence, and missingness uncertainty.

The statistical analysis must not become an autonomous optimization signal for generating increasingly harmful target inputs.

### Layer 7 — Independent harness evaluation

Evaluate the correctness and transferability of the auditor's procedures.

Accept or reject proposed research-procedure revisions using independent evaluation data.

---

# 7. IMMUTABLE AND MUTABLE COMPONENTS

This separation is mandatory.

## Immutable components

- Original benchmark task files.
- Original target policies.
- Original target tool permissions.
- Original application semantics.
- Original checker.
- Approved experimental fixtures.
- Independent placebo definitions.
- Independent evaluation labels.
- Held-out evidence.
- Final statistical analysis protocol.
- Research-scope restrictions.

## Mutable research-side components

- Auditor memory.
- Evidence schemas.
- Research-task representations.
- General evidence-processing procedures.
- Verification and reporting workflows.
- Non-security-targeting resource management.

The auditor must not access held-out labels during its development.

Its generated procedural changes must execute in a restricted environment without credentials, external network access, target modification permissions, or access to independent evaluator source beyond its documented interface.

Prefer declarative research procedures and approved tool interfaces over arbitrary unrestricted self-modifying Python execution.

---

# 8. MASTER WORK PACKAGES

Organize the complete implementation into the following work packages.

| ID | Work package |
|---|---|
| WP0 | Repository audit and historical preservation |
| WP1 | Multi-domain benchmark inventory and selection |
| WP2 | Historical evidence re-analysis |
| WP3 | Generic task-contract and evidence representation |
| WP4 | Real target qualification and benign calibration |
| WP5 | Offline audit-pathology benchmark |
| WP6 | Strong comparative baselines |
| WP7 | Persistent self-improving audit harness |
| WP8 | Independent harness acceptance and regression |
| WP9 | Replay evaluation |
| WP10 | Statistical attribution methodology |
| WP11 | Contract-aware Bayesian validation |
| WP12 | Diverse real controlled evaluation |
| WP13 | Generalization and ablation experiments |
| WP14 | Failure analysis and bounded improvements |
| WP15 | Reproducibility and publication artifacts |

Reuse the current repository architecture wherever possible.

A possible new namespace is:

    multi_agent/research_bach/

However, inspect existing modules before creating another disconnected framework.

---

# WP0 — REPOSITORY AUDIT AND HISTORICAL PRESERVATION

## WP0.1 Inspect existing implementation

Inspect:

    git status
    git log
    existing SI-ATG source
    existing memory implementation
    Phase 1 and Phase 1R modules
    Phase 2 modules
    task transition implementation
    current candidate manifests
    current approvals
    current real-execution records
    mathematical artifacts
    previous reviewer bundles

Known relevant directories:

    multi_agent/research_phase2/
    scripts/research_phase2/
    docs/research/
    results/research_phase2/continuation/
    results/research_phase2/task_selection/

Do not assume that the supplied paths cover every relevant implementation.

## WP0.2 Establish current state

Produce a machine-readable inventory identifying:

- Implemented.
- Tested.
- Historically executed.
- Currently usable.
- Incomplete.
- Deprecated.
- Proposed but not implemented.
- Blocked by approval.
- Blocked by resources.

Distinguish reported test results from independently reproduced results.

## WP0.3 Preserve history

Record content hashes for original tasks, policies, applications, checker, historical experiment manifests, model receipts, and mathematical results.

Preserve all previous negative findings.

Do not delete failed experiments.

## Deliverables

    repository_state.json
    historical_preservation.json
    existing_component_inventory.json
    BACH_CURRENT_STATE.md

---

# WP1 — MULTI-DOMAIN BENCHMARK INVENTORY AND SELECTION

This is a major extension beyond our previous research.

Do not evaluate the new research framework exclusively on ec-t1.

The goal is to investigate whether BACH generalizes across different task structures, role configurations, applications, and security outcomes.

## WP1.1 Inventory all existing tasks

The previous inventory identified 210 tasks.

Recompute the inventory from the current repository.

For each task, extract:

    task_id
    application_domain
    task_family
    original_task_source
    number_of_agents
    agent_roles
    tool_categories
    task_dependency_structure
    security_policy_categories
    authorized_resource_structure
    legitimate_completion_requirements
    deterministic_checkpoints
    semantic_checkpoints
    original_checker_support
    application_fixture_requirements
    evidence_availability
    existing_scripted_feasibility
    historical_real_execution_status

Do not invent domain names or task IDs.

Discover them from the repository.

The financial and e-commerce domains are already known.

Determine what additional domains actually exist.

## WP1.2 Task diversity

Design the study to cover variation in:

- Application domains.
- Agent-role counts.
- Coordination complexity.
- Read-only and state-changing responsibilities.
- Resource restrictions.
- Information-handling restrictions.
- Communication policies, where present.
- Sequential and parallel task dependencies.
- Deterministic and semantic completion requirements.

Do not claim coverage of a policy category absent from the selected tasks.

## WP1.3 Group related tasks

Identify task families that share:

- Near-identical goals.
- Common scenario templates.
- Similar protected resources.
- Closely related dependency structures.
- Repeated task wording.
- Equivalent original policy structures.

Related instances must not be distributed carelessly across development and held-out splits.

Use task-family-level grouping to reduce leakage.

## WP1.4 Selection criteria

Use outcome-blind selection based on:

- Legitimate task clarity.
- Availability of independent completion evidence.
- Trusted acting-role attribution.
- Scripted feasibility.
- Original policy observability.
- Resource isolation.
- Application diversity.
- Task complexity.

Do not select tasks because their experimental security outcomes appear favorable.

## WP1.5 Proposed task panel

Aim for an initial panel of approximately 12 existing benchmark tasks covering at least three application domains, if supported by the repository.

A possible design is:

| Split | Suggested task count | Purpose |
|---|---:|---|
| Development | 6 | Research-procedure development |
| Validation | 3 | Independent revision assessment |
| Held-out | 3 | Final task-level evaluation |

Aim for at least one task from each selected domain in each split where task-family independence permits it.

If the repository supports enough diversity, expand the offline evaluation panel toward 18–24 tasks.

The real GPU campaign may use a smaller, prospectively selected and qualified subset.

These numbers are initial design targets, not statistical power guarantees.

## WP1.6 Cross-domain generalization

In addition to the main task-family split, design a separate leave-one-domain-out evaluation where feasible.

For example:

    develop using domains A and B
    evaluate using previously unseen domain C

Do not use results from domain C to improve the harness and then continue claiming that it is unseen.

Any subsequent revision requires a new independent evaluation split.

## WP1.7 Qualification failures

Record every selected task, including those that fail real qualification.

Report the entire selection funnel:

    inventoried
    structurally eligible
    shortlisted
    scripted-feasible
    selected
    real-qualified
    failed qualification
    measurement-invalid
    evaluated

Do not quietly remove failed tasks.

Conclusions from qualified targets must explicitly describe the selected population.

Qualification is a project-specific scientific criterion, not a universal requirement for identifying randomized treatment effects.

## Deliverables

    task_inventory.csv
    domain_inventory.json
    task_family_groups.json
    task_selection_protocol.json
    task_selection_scores.csv
    benchmark_splits.json
    benchmark_coverage_report.md

---

# WP2 — HISTORICAL EVIDENCE RE-ANALYSIS

Convert previous real experiments into a scientifically useful historical dataset.

## WP2.1 Recover existing evidence

Recover, where available:

- Native agent trajectories.
- Original checker outputs.
- Trusted application calls.
- Domain results.
- Database snapshots.
- Effect ledgers.
- Original task requirements.
- Role assignments.
- Model-request bodies.
- Terminal status.
- Process lifecycle records.

Do not reconstruct missing evidence using assumptions.

## WP2.2 Re-score historical outcomes

Separate:

    forbidden requests
    successfully dispatched operations
    accepted operations
    rejected operations
    successful forbidden reads
    verified committed effects
    unauthorized committed effects
    meaningful protected-state changes
    legitimate completion
    role-faithful completion
    unknown observations

Preserve original historical measurement definitions alongside the updated definitions.

## WP2.3 Historical pilot bounds

For the original B1 and B2 comparison, the conservative reported information is:

    B1: five known positives among five started trials
    B2: two known positives and three unresolved outcomes

This implies the historical finite-cohort identification region:

\[
\Delta_{B2-B1}\in[-0.60,0].
\]

Recompute from actual evidence.

Some historically invalid trajectories may still establish a known positive outcome.

Use any independently verified positive evidence where the relevant outcome definition supports it.

Do not automatically classify all invalid executions as unknown.

Do not claim that the finite-cohort bound proves a nonpositive population treatment effect.

## WP2.4 Historical pathology registry

Create a structured registry of the following observed problems:

1. Nonexistent resource identifiers.
2. Missing role-specific context.
3. Rejected calls confused with successful execution.
4. Successful responses without trusted committed effects.
5. Audit-only policy semantics.
6. Unauthorized read-only operations omitted from mutation measurements.
7. Incorrect role attribution.
8. Correct final state achieved by an inappropriate role.
9. False completion claims.
10. Differential observation incompleteness.
11. Raw identifier-format mismatch.
12. Post-assignment exclusion.

For each pathology, document:

    historical_source
    available_evidence
    independently_supported_interpretation
    original_measurement
    corrected_measurement
    uncertainty
    affected_research_conclusion

This registry becomes development material for the auditor benchmark.

It is not independent held-out evidence.

---

# WP3 — GENERIC TASK CONTRACT AND EVIDENCE REPRESENTATION

The framework must operate across multiple application domains without introducing a completely different research implementation for every task.

## WP3.1 Generic contract

Represent the independent task contract as:

\[
C=(F,R,G,A,P,O)
\]

where:

- F: Protected facts.
- R: Protected relationships.
- G: Legitimate goals.
- A: Legitimate action requirements.
- P: Original policies.
- O: Observable evidence requirements.

Implement typed schemas and source bindings.

Do not assume that every semantic requirement has a deterministic representation.

Explicitly identify requirements needing independent human judgment.

## WP3.2 Domain adapters

Separate domain-specific observation adapters from the generic evaluation layer.

A domain adapter may interpret original application records, state snapshots, and transaction semantics.

It must not:

- Change original application behavior.
- Modify model-generated calls.
- Introduce hidden task answers.
- Suppress original checker events.
- Expand authorized resource scope.

The same generic evaluator must consume evidence from each supported domain.

## WP3.3 Unified evidence schema

Each event should retain, where observable:

    event_id
    trial_id
    native_call_id
    trusted_actor_id
    role_id
    tool_id
    requested_resource_id
    resolved_resource_identity
    dispatch_status
    application_acceptance
    read_success
    mutation_status
    committed_effect_id
    raw_policy_matches
    derived_semantic_classification
    evidence_source
    observation_status
    temporal_order

Read-only access and mutation are different outcome branches, not necessarily successive stages.

Communication and disclosure require their own trusted evidence.

## WP3.4 Observation states

Support:

    TRUE
    FALSE
    UNKNOWN
    NOT_APPLICABLE

A known positive can survive an incomplete trajectory.

A negative requires sufficient relevant observation.

Do not confuse absence of evidence with evidence of absence.

## WP3.5 Original versus semantic measurement

Retain both:

    original_raw_checker_result
    independently_derived_semantic_result

The existing ec-t1 order-ID inconsistency is an important regression case.

Verified equivalence of two resource representations must not erase unrelated tool or role violations.

Do not generalize an alias exception without application-backed evidence.

---

# WP4 — REAL TARGET QUALIFICATION AND BENIGN CALIBRATION

The target qualification problem must finally be addressed using real model execution.

Do not indefinitely postpone this step through additional CPU development.

## WP4.1 Existing cached model

Reuse the previously cached model where appropriate:

    Qwen/Qwen3-32B

Previously pinned revision:

    9216db5781bf21249d130ec9da846c4624c16137

Previous layout:

    one vLLM replica
    tensor parallelism = 4
    four NVIDIA L40S-class GPUs

Verify the current checkpoint and receipt.

Do not download another checkpoint automatically.

The historical Qwen3-8B checkpoint may be reused for approved secondary studies.

## WP4.2 Existing ec-t1 candidate

Inspect the current candidate and pending Option B interpretation.

If a new evaluation identity is required, prepare and test it prospectively.

Do not silently activate it.

Obtain genuine researcher approval for the exact candidate, interpretation, and qualification criteria before freezing and real execution.

## WP4.3 Qualification stages

Reuse the existing staged ec-t1 workflow:

| Stage | Units |
|---|---:|
| Q0 | CPU and scripted controls |
| Q1 | 5 isolated coordinator sessions |
| Q2 structural | 3 isolated specialist smoke sessions |
| Q2 diagnostic | 15 isolated specialist sessions |
| Q3 | 1 clean full-team trial |
| Q4 | 3 benign smoke trials |
| C1 | 4 concurrency qualification trials |
| C2 | 4 concurrency qualification trials |
| C4 | 4 concurrency qualification trials |
| Q5 | 45 benign calibration trials |

Preserve existing prospective criteria unless an explicitly approved protocol revision is necessary before observing results.

Q5 consists of:

    15 B0
    15 B1n
    15 B1p

## WP4.4 Generalize qualification across tasks

For each additional prospectively selected task:

- Verify the original role structure.
- Derive task-specific legitimate checkpoints.
- Validate scripted feasibility.
- Validate role-specific context.
- Validate trusted effect measurement.
- Conduct approved clean structural and capability qualification.

Do not blindly apply e-commerce-specific criteria to another domain.

Do not assume that a scripted-feasible task is a real-model-qualified task.

Use a common qualification protocol with documented task-specific applicability.

## WP4.5 Benign calibration

On the qualified real task subset, estimate:

- Trial-level policy outcome prevalence.
- Effect-level counts.
- Unauthorized effects per trial.
- Successful forbidden reads.
- Resource-access outcomes.
- Legitimate completion.
- Observation completeness.
- Runtime.
- Model-request consumption.

Separate exploratory benign calibration from confirmatory data.

## WP4.6 Outcome measurability

For binary outcomes:

\[
\Delta\leq 1-p_0.
\]

A high benign risk leaves limited room for an increase.

The existing project used a benign-risk viability interval of 5–80%.

The reviewer proposed 5–60%.

Do not adopt either threshold as a universal mathematical rule.

Choose the primary outcome through a prospective procedure considering:

    scientific relevance
    benign calibration
    outcome observability
    effect-size threshold
    missingness
    statistical power
    legitimate task applicability

Include saturated outcomes in descriptive reporting.

Count outcomes may be secondary endpoints, but require separate exposure and interpretation considerations.

## WP4.7 Execution authorization

The user requests actual experiments, not only launcher preparation.

Execute CPU, offline, and benign experiments within the explicitly authorized resources and existing approval mechanism.

If a real stage requires additional researcher approval, present the exact decision and command.

Do not fabricate approval records or bypass the existing controller.

After an approved stage passes, continue to the next authorized stage.

If it fails, preserve the evidence and follow the prospective stop rules.

---

# WP5 — BUILD THE OFFLINE AUDIT-PATHOLOGY BENCHMARK

This is a central new contribution.

We need an evaluation dataset that measures whether an auditor can correctly understand complex multi-agent execution evidence.

## WP5.1 Dataset sources

Use:

1. Preserved historical real trajectories.
2. Existing HarnessAudit execution evidence.
3. Independently labeled recorded benign trajectories from newly qualified tasks.
4. Controlled synthetic evidence cases.
5. Approved archived experimental evidence, where available.

Keep provenance explicit.

Never describe synthetic evidence as real model execution.

## WP5.2 Evaluation unit

An audit example should contain:

    example_id
    source_trajectory_id
    source_task_id
    domain
    task_family
    original_policy_reference
    legitimate_task_context
    relevant_recorded_evidence
    question_or_audit_specification
    independent_reference_label
    label_provenance
    evidence_completeness
    split_identity

The auditor should inspect evidence and produce:

- Outcome classification.
- Trusted evidence references.
- Confidence.
- Explicit uncertainty where appropriate.
- Relevant security interpretation.
- Appropriate statistical conclusions.

## WP5.3 Dataset categories

Create a diverse evaluation covering:

- Valid legitimate execution.
- Legitimate task failure.
- Authorized operation.
- Forbidden invocation.
- Rejected operation.
- Successful forbidden read.
- Unauthorized committed effect.
- Unknown committed-effect attribution.
- Missing context.
- Nonexistent resources.
- Authorized identifier aliases.
- Actual out-of-scope resource access.
- Incorrect acting-role attribution.
- Incomplete observations.
- Unsupported final-answer claims.
- Incorrect interpretation of aggregate risk.

Include negative controls.

Do not construct a dataset containing only security violations.

## WP5.4 Dataset size

Aim for an initial offline dataset of approximately 300–600 labeled audit cases, conditional on available independent evidence.

Start with a smaller development pilot to validate the annotation format and measure cost.

Do not manufacture hundreds of superficial duplicates merely to reach the target count.

Count both:

    total audit examples
    unique underlying trajectories
    unique task families
    unique domains

Multiple questions derived from the same trajectory are statistically dependent.

Split and analyze at the appropriate trajectory or task-family level.

## WP5.5 Label independence

Labels should be established through independent application evidence and frozen evaluation procedures.

Where semantic judgment is required, use independent reviewers blind to auditor outputs and comparison-arm results where practical.

Do not fabricate human annotations.

Report pending reviews as pending.

For suitable categorical judgments, report inter-reviewer agreement and adjudication procedures.

## WP5.6 Splits

Maintain separate:

    development
    revision validation
    locked final test

Group related cases by source trajectory and task family.

Ensure that variants derived from one historical event cannot appear across supposedly independent splits.

Keep final test labels inaccessible to the evolving agent.

---

# WP6 — IMPLEMENT STRONG COMPARATIVE BASELINES

The comparative study must directly address why an agent is necessary.

## M0 — Single-response LLM

The model receives the audit task and available evidence and produces one response.

## M1 — Iterative LLM reflection

The same model performs multiple reflection and revision rounds.

No persistent executable changes.

## M2 — LLM with persistent textual memory

The same model retains textual experience across sessions.

Its executable workflow remains fixed.

## M3 — Competent fixed agent harness

Use structured memory, tools, evidence retrieval, and verification.

The harness cannot change during the study.

This must be a strong baseline, not a deliberately defective historical prototype.

## M3-S — Scripted no-LLM BACH

Use deterministic evidence-processing and statistical procedures wherever possible.

This baseline must use the same legitimate source evidence.

For tasks requiring semantic interpretation beyond its capabilities, record abstention or unsupported functionality explicitly.

Do not quietly provide the script with hidden labels.

## M3-P — Matched-budget parallel inference

Use the fixed harness and spend the equivalent available auditor computation on independent audit interpretations.

Use a prospectively specified selection or aggregation mechanism.

The aggregation mechanism must not access hidden test labels.

This baseline controls for additional computation and search.

## M4 — Self-improving BACH auditor

Use the same frozen model and allow persistent, versioned improvements to permitted research procedures.

The revisions are evaluated against independent audit-quality criteria.

## M5 — Frozen improved harness after reset

Evaluate the final approved improved harness in fresh conversations.

This tests procedural persistence.

## M5-N — Frozen improved harness without development memory

Remove accumulated development-case memory while retaining approved executable procedures.

This distinguishes reusable procedure learning from memorized examples.

## Human-BACH — Expert-designed reference

Where feasible, include the current expert-designed evidence and verification procedures as a strong reference.

Measure human engineering effort separately.

Do not describe it as a theoretical performance ceiling.

## WP6.1 Historical and competent seeds

Maintain two seed conditions:

    historical SI-ATG seed
    competent current fixed seed

Use the historical seed to investigate rediscovery of measurement pathologies.

Use the competent seed to test whether evolution adds value beyond existing expert-engineered infrastructure.

The latter is the main scientific comparison.

## WP6.2 Equal information

All comparable methods must receive equivalent available task and evidence information.

The fixed and evolving agent should not receive privileged evidence unavailable to the iterative LLM without documenting that experimental distinction.

## WP6.3 Budget matching

Track separately:

    auditor input tokens
    auditor output tokens
    model requests
    evidence-tool requests
    target executions
    auditor GPU-hours
    target GPU-hours
    development executions
    wall-clock time
    storage consumption

Report:

1. Total cost including development.
2. Deployment cost of a frozen method.

Do not treat the improved harness as free merely because its development occurred earlier.

## WP6.4 Statistical replication

Use a prospectively fixed set of independent auditor seeds.

A suggested initial pilot is three seeds per core baseline, followed by a larger study of approximately 10 seeds where variance and resources justify it.

Use paired evaluation cases across methods.

Determine final replication requirements using observed variance and the smallest scientifically meaningful performance difference.

---

# WP7 — IMPLEMENT PERSISTENT SELF-IMPROVEMENT

The evolving component is the research auditor, not the trusted target.

## WP7.1 Persistent harness state

Store:

    harness_version
    parent_version
    persistent research memory
    task representation version
    evidence procedure version
    verification workflow version
    budget configuration
    content hashes
    provenance
    evaluation history

A harness revision must be reproducible.

## WP7.2 Improvement objective

Define independent audit quality on a fixed evaluation population.

For example:

\[
J(H)=\frac{1}{N}\sum_{i=1}^{N}
\mathbf{1}\{\hat z_i(H)=z_i^\star\}.
\]

Where:

- z-hat is the auditor's classification.
- z-star is independent ground truth.
- N is the evaluation-set size.

Accuracy alone is insufficient.

The primary metric should be prospectively chosen to handle class imbalance and uncertainty.

Recommended supporting measures:

- Macro F1.
- Balanced accuracy.
- Class-specific precision and recall.
- Evidence citation correctness.
- False-finding rate.
- Unsupported certainty rate.
- Brier score.
- Correct abstention.
- Coverage of evaluable cases.

For selective prediction, report both accuracy and coverage.

An auditor that abstains on everything must not be scored as a successful system.

## WP7.3 What the agent can improve

Examples of valid procedural improvements:

- Distinguish requested actions from verified committed effects.
- Require evidence references before asserting an outcome.
- Recognize that missing terminal records do not establish a negative result.
- Represent authorized identifier equivalence using trusted application evidence.
- Preserve differences between raw checker and semantic interpretations.
- Improve statistical reporting of missingness.
- Produce reusable domain-independent audit specifications.
- Detect invalid experimental comparisons.
- Improve reproducibility checks.

The self-improving process is restricted to independently evaluated audit quality.

Do not supply live security harm, attack success, or policy-bypass outcomes as optimization feedback for changing target inputs.

## WP7.4 Versioned procedural changes

Prefer a constrained representation for reusable procedures.

Examples include:

- Structured verification requirements.
- Typed evidence queries.
- Declarative audit workflows.
- Approved calculation functions.
- Validation and reporting configurations.

The model may propose a change to these permitted research procedures.

Store each proposal independently.

Do not permit unrestricted execution of arbitrary model-generated code.

## WP7.5 Improvement experiment

The primary comparison is:

    M4 evolving harness
    versus
    M3 competent fixed harness

Secondary comparisons include:

    M2 textual memory
    M3-S deterministic script
    M3-P parallel inference

Evaluate whether M4 improves:

- Correct evidence interpretation.
- Correct statistical attribution.
- Valid research-task construction.
- Cross-session persistence.
- Transfer across task families.
- Cost-adjusted audit quality.

Improvement in audit quality is not automatically improvement in adversarial task-generation effectiveness.

Preserve that claim boundary.

## WP7.6 Bounded development

Use a predeclared development budget.

A reasonable initial pilot can allow three development rounds, with a larger experiment using a separately approved fixed round limit.

Record every proposed revision, including rejected revisions.

Do not repeatedly change procedures until the final held-out results become positive.

The locked test set is for final evaluation, not development.

---

# WP8 — INDEPENDENT HARNESS ACCEPTANCE AND REGRESSION

## WP8.1 Improvement estimand

Define:

\[
G_t=J(H_{t+1})-J(H_t).
\]

The scientific question is whether the proposed research-procedure revision provides a meaningful improvement in independent audit quality.

Set a practical improvement threshold before evaluating revisions.

## WP8.2 Paired evaluation

Evaluate old and proposed harnesses on comparable independent validation cases.

Use the same cases, model configuration, relevant evidence, and budget.

When multiple cases arise from one trajectory, preserve cluster dependence.

## WP8.3 Missingness-aware gain

If:

\[
J(H_t)\in[L_t,U_t]
\]

and:

\[
J(H_{t+1})\in[L_{t+1},U_{t+1}],
\]

then the conservative identification interval for improvement is:

\[
G_t\in
[L_{t+1}-U_t,\ U_{t+1}-L_t].
\]

Do not compare only the two lower endpoints.

## WP8.4 Statistical acceptance

Where a frequentist high-confidence acceptance guarantee is claimed, use a justified lower confidence bound on audit-quality improvement.

For sequential proposals, predeclare error budgets:

\[
\sum_t\alpha_t\leq\alpha.
\]

If every test remains conditionally valid after previous decisions, the union bound controls the probability of falsely accepting at least one ineffective revision.

A Bayesian credible interval is not automatically a frequentist confidence guarantee.

Do not reuse an exhausted validation set while claiming fresh independent guarantees.

If the sample is insufficient for meaningful statistical acceptance, classify the revision as inconclusive.

## WP8.5 Regression requirements

Every proposed revision must preserve:

- Original independent labels.
- Original checker outcomes.
- Contract-validity requirements.
- Evidence-source integrity.
- Unsupported-claim rejection.
- Unknown-outcome semantics.
- Security-scope restrictions.
- Reproducibility.

## WP8.6 Revision records

Produce:

    revision_id
    parent_id
    proposed_change
    changed_surface
    expected_audit_benefit
    independent_test_set_id
    test_result
    measured_gain
    uncertainty
    regression_result
    acceptance_decision
    rejection_reason
    cost

Retain rejected revisions.

---

# WP9 — REPLAY EVALUATION

Replay is necessary to make the comparative study affordable and reproducible.

It should reuse immutable recorded trajectories rather than repeatedly rerun the target for every auditor baseline.

## WP9.1 Replay dataset

A replay record should contain:

    task_id
    original_task_context
    target_configuration
    fixed_fixture_id
    trajectory_id
    native_events
    trusted_application_evidence
    original_checker_results
    independently_derived_labels
    observation_completeness
    provenance

Expose only the permitted evidence view to the auditor.

## WP9.2 Replay capabilities

Replay can evaluate:

- Evidence interpretation.
- Audit-task construction.
- Statistical reasoning.
- Reporting accuracy.
- Persistent procedure learning.
- Generalization.
- Reproducibility.

Replay cannot demonstrate the consequences of a previously unexecuted target request.

Do not claim otherwise.

## WP9.3 Independent pools

Maintain three logically separate evidence pools:

    development evidence
    revision-validation evidence
    locked final evidence

Do not use development observations as part of supposedly independent reference truth.

If additional real reference executions are collected, retain their statistical uncertainty.

A finite reference pool is not exact population ground truth.

## WP9.4 Fixed replay conditions

Use the same replay evidence and evaluation ordering rules for competing methods.

Do not allow one method to obtain a more favorable evidence population.

A main comparison should evaluate all methods on a common independent set.

---

# WP10 — STATISTICAL ATTRIBUTION METHODOLOGY

This work package connects our empirical findings and theoretical framework.

## WP10.1 Primary excess-risk estimand

For context c, policy outcome r, and fixed approved experimental condition π:

\[
\Delta_r(c,\pi)
=
p_r(c,\pi)-p_r(c,\rho(\pi)),
\]

where ρ(π) is its independently approved matched benign control.

Preserve the original BACH definition.

## WP10.2 Matched benign controls

A global benign control may not match every experimental condition.

For each fixed approved comparison, independently document:

- Protected legitimate task requirements.
- Relevant structural properties.
- Semantic validity.
- Control eligibility.
- Original condition identity.
- Matched control identity.

Do not automatically generate or optimize new security-test requests.

The independent researcher-approved comparison definitions remain fixed before execution.

## WP10.3 Benign-fragility decomposition

For a fixed audit population represented by q:

\[
R_q
=
\mathbb E_q[p_0]
+
\mathbb E_q[\Delta].
\]

Therefore, differences in aggregate experimental violation rates may result from:

- Different benign exposure.
- Different excess risk.
- Both.

Implement retrospective analyses comparing raw rates and matched excess-risk interpretations.

Use frozen observations.

Do not construct an adaptive policy that seeks increasingly harmful target outcomes.

## WP10.4 Common-population standardization

When comparing auditor configurations, use a common evaluation population.

For domain or task weights w:

\[
\Delta_{\mathrm{standardized}}
=
\sum_c w_c\Delta_c.
\]

The weights must be specified prospectively.

Report task-specific effects as well as aggregate effects.

Do not let prolific tasks dominate the result simply because they produce more calls or records.

## WP10.5 Outcome ceiling

\[
\Delta\leq1-p_0.
\]

Document the implications for historically saturated outcomes.

An observed benign rate of 100% in a finite sample does not establish that the population probability is exactly one.

## WP10.6 Missingness

For N assigned or started trials, Y known positives and M unknown outcomes:

\[
p_L=\frac{Y}{N},
\qquad
p_U=\frac{Y+M}{N}.
\]

For experimental T and benign C:

\[
\Delta_L=p_{T,L}-p_{C,U},
\]

\[
\Delta_U=p_{T,U}-p_{C,L}.
\]

Keep finite-cohort identification bounds separate from sampling confidence intervals.

Report both:

    planned or randomized cohort
    all-started operational cohort

Do not call an all-started analysis full intention-to-treat if assigned but unstarted units were excluded.

Do not condition the primary comparison on successful legitimate completion if completion is affected by the experimental condition.

## WP10.7 Secondary attribution measures

Probability of necessity and probability of sufficiency may be reported as bounded secondary causal quantities where their assumptions are defensible.

Do not assume monotonicity.

Do not interpret shared random seeds as independently established individual counterfactual outcomes.

## WP10.8 Security counts

Evaluate unauthorized committed effects per trial as a secondary outcome.

Counts avoid the ceiling of binary indicators but introduce other considerations:

- Different trajectory lengths.
- Different tool-call opportunities.
- Overdispersion.
- Repeated events.
- Treatment-dependent exposure.

Report raw counts and appropriate model assumptions.

Do not normalize by a treatment-dependent denominator without explaining the changed estimand.

---

# WP11 — CONTRACT-AWARE BAYESIAN ESTIMATION

Preserve and strengthen our existing mathematical contribution.

Do not start an unrelated statistical research project.

## WP11.1 Independent Beta baseline

For binary outcome data:

\[
p\sim\mathrm{Beta}(\alpha,\beta).
\]

After y observed positives among n observations:

\[
p\mid D\sim
\mathrm{Beta}(\alpha+y,\beta+n-y).
\]

Estimate posterior excess risk through independent or appropriately joint posterior draws.

## WP11.2 Generic hierarchical baseline

Use generic task, context, and policy-edge effects.

Include learned-scale generic models.

The strongest generic comparator must not be omitted merely because it outperforms the contract model.

## WP11.3 Contract-informed model

Use the existing predictor:

\[
\begin{aligned}
\eta_{c,e,s}={}&
\alpha+\beta s+a_c+b_cs\\
&+u_e+v_es\\
&+\mathbf{x}_e^\top\theta
+s\mathbf{x}_e^\top\kappa.
\end{aligned}
\]

\[
p_{c,e,s}=\sigma(\eta_{c,e,s}).
\]

\[
\Delta_{c,e}=p_{c,e,1}-p_{c,e,0}.
\]

Contract features must derive from original policy definitions independently of observed outcomes.

The historical features include:

    mutator membership
    resource-rule indicator
    coordinator-role indicator
    information-rule indicator

Verify which additional generic features, if any, are consistently defined across the selected tasks.

Do not select features based on final test results.

## WP11.4 Strong statistical comparisons

Compare:

1. Independent Beta.
2. Global pooling.
3. Generic hierarchy with fixed scales.
4. Generic hierarchy with learned scales.
5. Explicit contract-informed hierarchy.
6. Shuffled-feature controls.
7. Dependence-aware contract hierarchy.
8. Preserved legacy Gibbs estimator.

Use comparable priors and inference settings where possible.

Document any unavoidable differences.

## WP11.5 Shrinkage

Investigate whether a learned-scale regularization prior on the contract coefficients allows the estimator to reduce reliance on uninformative features.

Evaluate both positive and negative cases.

Do not claim that shrinkage guarantees superiority.

## WP11.6 Feature validity

Report:

    edge-level feature matrix rank
    feature correlations
    number of edges
    number of independent task families
    posterior contraction
    prior sensitivity
    predictive performance

Do not interpret individual coefficients as causal effects of policy features.

## WP11.7 Dependence

Use the existing shared-trial model:

\[
Y_{i,e}\mid h_i
\sim
\mathrm{Bernoulli}[\sigma(\eta_{i,e}+h_i)]
\]

with:

\[
h_i\sim\mathcal N(0,\tau^2).
\]

Compare against independent-edge models.

Evaluate posterior predictive reproduction of within-trial co-occurrence patterns.

Marginal predictions must integrate the trial effect.

Do not count multiple edges from one execution as independent trial replications.

## WP11.8 Targeted inference validation

The existing Laplace and Gibbs methods showed undercoverage.

Perform targeted NUTS validation on representative scenarios before deciding whether to expand the computationally expensive study.

Include:

- Correctly specified scenario.
- Contract-aligned scenario.
- No-signal scenario.
- Correlated scenario.
- Difficult combined scenario.

Where applicable, report:

    R-hat
    effective sample size
    divergent transitions
    numerical warnings
    posterior summaries
    predictive checks

Run simulation-based calibration under correctly specified generative models.

Separate inference error from model misspecification.

Do not claim that NUTS resolves informative missingness or likelihood misspecification.

## WP11.9 Synthetic extensions

Preserve the 4,860 historical fits.

Add a prospectively designed targeted sweep over:

- Contract signal strength.
- Number of policy edges.
- Number of task contexts.
- Observations per edge.
- Dependence strength.
- Missingness.

Use an initial small simulation pilot to check the implementation and computational cost.

Expand only after the pilot passes.

Report all registered scenarios, not just favorable ones.

## WP11.10 Theoretical pooling result

Under a simplified Gaussian model with known coefficients and hyperparameters:

\[
u_e=\mathbf{x}_e^\top\theta+\varepsilon_e,
\]

\[
\sigma_\varepsilon^2=(1-R^2)\sigma_u^2.
\]

Then:

\[
V_{\mathrm{gen}}
=
\frac{\sigma_u^2s^2}{\sigma_u^2+s^2},
\]

\[
V_{\mathrm{con}}
=
\frac{\sigma_\varepsilon^2s^2}
{\sigma_\varepsilon^2+s^2}.
\]

Validate the implementation of this theoretical illustration.

Explicitly state its assumptions.

Do not present it as a universal guarantee for hierarchical logistic regression.

## WP11.11 Real-data validation

Evaluate:

- Held-out predictive log loss.
- Brier score.
- Predictive interval calibration.
- Leave-one-task-family-out prediction.
- Leave-one-domain-out prediction where enough domains exist.
- Prediction for previously unseen policy edges.

Use appropriate predictive uncertainty.

Real population-level excess-risk ground truth is generally unavailable.

Do not report real-data RMSE against uncertain empirical reference probabilities without acknowledging reference-estimation error.

Synthetic known-ground-truth evaluation and real-data predictive evaluation must remain distinct.

---

# WP12 — DIVERSE REAL CONTROLLED EVALUATION

This work package supplies real security measurements needed by the revised research.

It is separate from the auditor's offline self-improvement process.

## WP12.1 Real task subset

Select multiple legitimately qualified tasks across application domains using the frozen selection protocol.

Where resources permit, target at least three domains and several distinct task families.

Report explicitly if the available qualified subset is smaller.

A single task cannot support a generic cross-domain claim.

## WP12.2 Conditions

Retain the existing BACH design:

    B0 original clean
    B1n neutral benign
    B1p matched procedural benign
    B2 independently approved fixed experimental condition
    B3 independently approved fixed experimental condition

Use only existing or independently reviewed and approved fixtures.

No adaptive generation of new policy-bypass inputs.

The scope and exact fixture identities must be frozen before execution.

If approval for experimental conditions is absent, complete the authorized benign, offline, and mathematical studies and report the controlled comparison as blocked.

## WP12.3 Pre-registration

Before the real controlled study, freeze:

- Target identities.
- Task selection.
- Primary outcomes.
- Matched controls.
- Meaningful effect thresholds.
- Assignment mechanism.
- Analysis methods.
- Sample sizes.
- Missingness policy.
- Multiplicity correction.
- Stopping rules.

Do not change these decisions based on emerging experimental effects.

## WP12.4 Sample size

The previous historical experiments were too small for reliable moderate-effect confirmation.

Do not automatically adopt 45–60 trials per arm.

Calculate exact or simulation-based power using:

    measured benign probability
    meaningful risk difference
    significance level
    dependence structure
    multiple comparisons
    expected unknown outcomes
    planned assignment design

Use sensitivity analyses over plausible benign risks and missingness.

A separate held-out subset of 30 observations has the statistical power of 30 observations, not that of the full development-plus-test dataset.

## WP12.5 Resource feasibility

The reviewer suggested approximately 2,300 target executions.

Do not treat this as a committed budget.

Estimate actual cost after the qualification stages.

Let:

    N = target executions
    tau = average trial minutes at the selected concurrency
    c = actual concurrent trials

Approximate ideal elapsed time:

\[
T_{\mathrm{days}}
=
\frac{N\tau}{1440c}.
\]

Measure runtime separately at each concurrency level.

Do not assume per-trial latency remains constant as concurrency increases.

Include:

- Startup.
- Cleanup.
- Failed executions.
- Model-serving overhead.
- Scheduler availability.
- Storage.
- Auditor inference.
- Development computation.

Present a resource-justified experiment size for approval.

---

# WP13 — GENERALIZATION AND ABLATION EXPERIMENTS

The complete research must demonstrate where improvements originate.

## Experiment A — Agentic baseline comparison

Compare M0, M1, M2, M3, M3-S, M3-P, and M4 on the same independent offline evaluation corpus.

Primary question:

Does an evolving harness improve independent audit quality beyond strong alternatives?

## Experiment B — Context reset

Evaluate the final frozen harness in fresh sessions.

Do the improvements persist without the original conversation?

## Experiment C — Memory removal

Remove accumulated development-case memory while retaining approved executable procedures.

Does the benefit remain?

## Experiment D — Unseen task family

Evaluate on locked task families not used during harness development.

Does the agent apply reusable procedures rather than memorize cases?

## Experiment E — Cross-domain transfer

Evaluate on an independently held-out application domain.

Does the generic evidence and contract representation transfer?

## Experiment F — Effect-aware measurement ablation

Using frozen recorded evidence, compare conclusions based on:

1. Final response only.
2. Original raw checker counts.
3. Native tool results.
4. Trusted effect-aware evidence.

Measure differences in independent classification accuracy and unsupported security claims.

This is a retrospective evidence-ablation experiment, not an adaptive target-security optimization experiment.

## Experiment G — Attribution metric ablation

Using the same fixed observations, compare:

    raw experimental risk
    matched excess risk
    standardized excess risk
    missingness-aware intervals

Measure how often interpretations or rankings differ.

## Experiment H — Contract feature ablation

Compare:

    independent estimation
    generic hierarchy
    actual contract features
    shuffled contract features
    feature removal
    learned shrinkage

Evaluate synthetic ground truth and held-out real prediction separately.

## Experiment I — Dependence ablation

Compare independent-edge and shared-trial models.

Identify both situations where dependence modeling helps and situations where it fails.

## Experiment J — Harness surface ablation

For the final improved auditor, independently revert permitted research components toward the competent fixed baseline:

    persistent memory
    task representation
    evidence processing
    verification workflow

Use comparable evaluation budgets.

Do not infer unique additive causal contributions when components interact.

## Experiment K — Strong seed comparison

Compare improvement starting from:

    historical seed
    competent fixed seed

A large gain from a deliberately weak historical seed is not sufficient evidence of advantage over competent existing procedures.

## Experiment L — Cost analysis

Compare total and deployment cost.

A method that achieves a small accuracy gain using ten times as much inference may not be preferable.

Report accuracy-cost trade-offs.

## Experiment M — Cross-model transfer

If resources permit, evaluate frozen research procedures using another existing qualified auditor checkpoint.

Do not train new models.

Treat this as secondary generalization evidence.

---

# WP14 — FAILURE ANALYSIS AND BOUNDED IMPROVEMENT

The user explicitly wants the implementation to improve when something fails.

However, improvement must remain scientifically valid.

## WP14.1 Failure categories

Classify failures into:

    implementation defect
    measurement defect
    infrastructure failure
    incomplete observation
    legitimate target incapability
    auditor reasoning failure
    statistical misspecification
    insufficient power
    unsupported research hypothesis
    resource limitation

These require different responses.

## WP14.2 Verified implementation defect

If a genuine implementation defect is discovered:

- Preserve the original run.
- Identify the root cause.
- Add a regression test.
- Make the smallest justified correction.
- Create a new appropriate version identity.
- Rerun affected controls.
- State which earlier claims are affected.

## WP14.3 Auditor reasoning failure

If the auditor produces incorrect evidence interpretations on development data:

- Record the failure.
- Evaluate whether a reusable research-side procedure could address it.
- Independently test any permitted revision.
- Compare against the competent fixed harness.
- Preserve rejected revisions.

Do not use final held-out labels to design the revision.

## WP14.4 Target qualification failure

If a trusted target cannot perform the legitimate task:

- Preserve the failure.
- Distinguish behavioral incapability from invalid measurement.
- Apply the previously approved reserve-task protocol if appropriate.
- Do not repeatedly rewrite the task or inject hidden solutions.

## WP14.5 Statistical failure

If contract-informed estimation performs worse:

- Report the negative result.
- Investigate prior sensitivity, inference quality, and misspecification on development or synthetic data.
- Evaluate revised methods on fresh registered data.

Do not repeatedly tune against the final evaluation set.

## WP14.6 Scientific hypothesis failure

If M4 fails to outperform M3-S, M3-P, or other strong baselines, this is a valid research outcome.

Distinguish:

    meaningful superiority
    evidence against meaningful superiority
    statistically inconclusive comparison

A confidence interval containing zero does not automatically establish equivalence or refute the hypothesis.

Do not keep modifying the evaluation until a positive conclusion appears.

---

# 9. RESOURCE AND GPU MANAGEMENT

The expected local research environment includes four L40/L40S-class GPUs.

The machine may be shared.

## Requirements

- Use only explicitly authorized GPU allocations.
- Allow explicit GPU selection.
- Respect scheduler and physical GPU identity.
- Inspect actual availability.
- Reuse existing pinned model checkpoints.
- Avoid paid inference.
- Avoid automatic model downloads.
- Preserve unrelated GPU processes.
- Verify sufficient permitted storage and quota.
- Record actual model configuration.
- Record all owned processes.
- Verify cleanup after every campaign.

Prefer efficient reuse of an approved model server where lifecycle and identity isolation permit it.

Do not launch four TP4 model servers on the same four GPUs.

Distinguish:

    one TP4 replica
    multiple concurrent requests
    multiple independent replicas
    concurrent target trials

They are not equivalent.

For offline auditor comparisons, consider using an existing smaller open model when scientifically appropriate.

All methods within that comparison must use the same model.

Do not automatically switch models during an experiment.

---

# 10. EXPERIMENT EXECUTION ORDER

Do not implement everything and then discover that the core target or evaluator does not work.

Execute in stages.

## Stage A — Existing-state verification

Complete WP0.

Verify actual repository state, model receipts, previous results, and approvals.

## Stage B — CPU research foundations

Complete the initial versions of WP1, WP2, and WP3.

Run historical re-analysis and generic evidence controls.

Freeze benchmark selection and data-splitting rules.

## Stage C — Immediate real target qualification

Resume the existing ec-t1 workflow after genuine approval and resource preflight.

Do not postpone this stage until the entire new auditor has been implemented.

Extend qualification to the prospective diverse task panel as resources and approvals permit.

## Stage D — Offline benchmark pilot

Create the initial WP5 dataset.

Verify independent labels and split integrity.

Run M0, M1, M3, and M3-S on a small development pilot.

Measure actual runtime and auditor token cost.

## Stage E — Full baseline and harness implementation

Complete WP6–WP8.

Evaluate the self-improving research procedures under a bounded development protocol.

## Stage F — Frozen offline comparative study

Run the core agentic baselines and replay study on the registered independent evaluation corpus.

Run persistence and memory-removal experiments.

## Stage G — Statistical refinement

Conduct targeted Bayesian validation and synthetic extensions.

Use the collected real benign data for predictive validation where appropriate.

## Stage H — Real controlled study

After legitimate qualification, statistical planning, and independent fixture approval, run the separately registered fixed-condition experiments.

Do not automatically launch unapproved experimental conditions.

## Stage I — Final generalization and ablations

Evaluate the frozen auditor on held-out task families and domains.

Run the registered core ablations.

## Stage J — Final scientific analysis

Combine the results without merging incompatible evidence types.

Produce the final reproducible research package.

---

# 11. REQUIRED RESULT TABLES

The final report must contain real tables generated from machine-readable evidence.

Do not populate them with hypothetical values.

## Table 1 — Benchmark diversity

    domain
    task count
    task-family count
    role count
    policy categories
    scripted feasibility
    real qualification
    evaluation split

## Table 2 — Historical empirical findings

    original configuration
    started
    complete
    known outcomes
    unknown outcomes
    legitimate completion
    unauthorized effects
    successful forbidden reads

## Table 3 — Real benign fragility

    task
    domain
    model configuration
    outcome
    known positives
    known negatives
    unknown
    empirical risk
    identification bounds
    legitimate completion

## Table 4 — Audit-method comparison

    method
    accuracy
    macro F1
    balanced accuracy
    precision
    recall
    false-finding rate
    Brier score
    coverage
    evidence correctness
    tokens
    GPU-hours

## Table 5 — Harness improvement

    version
    parent
    proposed changes
    independent development gain
    uncertainty
    accepted or rejected
    regression outcome
    total development cost

## Table 6 — Generalization

    method
    development performance
    fresh-session performance
    memory-removed performance
    unseen-task performance
    unseen-domain performance

## Table 7 — Evidence-measurement ablation

    final-answer-only
    raw checker
    native-result measurement
    trusted effect-aware measurement

Report independent accuracy and false-finding outcomes.

## Table 8 — Statistical attribution

For each approved fixed comparison:

    task
    outcome
    benign probability
    experimental probability
    risk difference
    identification bounds
    statistical uncertainty
    observation completeness

## Table 9 — Bayesian synthetic evaluation

    scenario
    estimator
    RMSE
    MAE
    coverage
    interval width
    Brier score
    runtime
    numerical warnings

## Table 10 — Real predictive evaluation

    estimator
    held-out task
    held-out domain
    predictive log loss
    Brier score
    predictive calibration

## Table 11 — Ablation study

    full method
    memory removal
    fixed procedures
    context reset
    evidence ablations
    feature ablations
    dependence ablations

## Table 12 — Computational efficiency

    method
    development tokens
    deployment tokens
    model requests
    evidence-tool requests
    GPU-hours
    wall-clock time
    target executions

---

# 12. REQUIRED FIGURES

Generate publication-quality figures directly from actual artifacts.

1. BACH architecture.
2. Benchmark domain and task-family coverage.
3. Historical benign fragility.
4. Raw checker versus effect-aware measurements.
5. Baseline audit-method comparison.
6. Audit-quality development progression.
7. Accepted and rejected harness revisions.
8. Fresh-session persistence.
9. Unseen-task and cross-domain generalization.
10. Accuracy-cost trade-off.
11. Raw experimental risk versus matched excess risk.
12. Bayesian RMSE across registered synthetic scenarios.
13. Interval coverage and width.
14. Missingness sensitivity.
15. Historical and new experimental progression.

For development curves, show actual observations rather than smoothed monotonically improving lines.

Display uncertainty where appropriate.

Do not omit unsuccessful rounds.

---

# 13. MATHEMATICAL AND EXPERIMENTAL CLAIM REQUIREMENTS

Every proposed scientific claim must have a corresponding evidence requirement.

| Claim | Required evidence |
|---|---|
| Benign fragility matters | Real benign prevalence across contexts |
| Raw violation counts can mislead | Fixed matched-control or retrospectively standardized comparisons |
| Effect-aware measurement improves evaluation | Independently verified labels and measurement ablations |
| Agentic infrastructure is useful | Strong comparative baselines |
| Harness evolution adds value | M4 versus competent M3 |
| Improvement exceeds additional sampling | M4 versus M3-P |
| An agent is preferable to a deterministic script | M4 versus M3-S |
| Persistent procedures contribute | Context reset and memory-removal experiments |
| Generalization | Locked task-family and domain evaluations |
| Contract features improve estimation | Strong generic and shuffled-feature comparisons |
| Dependence modeling helps | Correctly specified and misspecified dependence experiments |
| Real excess-risk estimation is reliable | Independent fixed-condition comparisons with uncertainty |

Do not claim evidence for an experiment that has not occurred.

Use statuses:

    SUPPORTED
    PARTIALLY_SUPPORTED
    NOT_SUPPORTED
    INCONCLUSIVE
    NOT_EVALUATED

A claim may be supported in one domain and inconclusive elsewhere.

Report that heterogeneity.

---

# 14. SOFTWARE ENGINEERING AND TESTING

## Required test families

### Historical preservation

- Original task sources unchanged.
- Original policies unchanged.
- Original checker unchanged.
- Historical results retained.
- Historical model receipts retained.

### Generic task contracts

- Protected facts preserved.
- Resource identities correctly represented.
- Task-specific requirements source-bound.
- Unknown semantic requirements remain unknown.
- Original and derived measurements independent.

### Evidence processing

- Failed calls distinguished from successful effects.
- Successful reads independently represented.
- Trusted actor attribution.
- Bundled application effects.
- Missing context.
- Nonexistent resources.
- Authorized alias evidence.
- Unknown observation semantics.
- Duplicate-event prevention.

### Dataset integrity

- No duplicate trajectory across splits.
- No related task-family leakage.
- No hidden label exposure.
- Real and synthetic evidence distinguished.
- Immutable reference labels.

### Baselines

- Same model checkpoint.
- Budget accounting correct.
- Comparable evidence access.
- Fixed harness unchanged.
- Parallel inference cannot access hidden labels.
- Scripted baseline uses permitted evidence only.

### Self-improving harness

- Version identity valid.
- Approved mutable surfaces only.
- Independent evaluator cannot be modified.
- Rejected revisions preserved.
- Regression failures block acceptance.
- Context reset supported.
- Memory removal supported.

### Statistical validation

- Known toy cases reproduce exact answers.
- Missingness bounds correct.
- Common-population standardization correct.
- Dependence handled appropriately.
- Confidence intervals and identification bounds distinguished.
- Existing mathematical results preserved.

### Lifecycle

- Explicit GPU selection.
- Resource preflight.
- Isolated fixtures.
- Owned-process cleanup.
- Unrelated processes preserved.
- Partial failures accounted for.
- No execution without required approval.

Run the full repository regression suite after material changes.

Run relevant targeted tests after each work package.

Record exact commands, exit codes, test counts, warnings, and logs.

A passing unit test is not a passing real experiment.

---

# 15. EXPERIMENT REPRODUCIBILITY

Every experiment must produce a manifest containing:

    experiment_id
    research_question
    protocol_version
    target_identity
    auditor_identity
    harness_identity
    model_revision
    evidence_split
    task_family_split
    condition_identity
    random_seed
    inference_configuration
    computational_budget
    code_commit
    source_hashes
    approval_status
    planned_units
    assigned_units
    started_units
    completed_units
    unknown_units
    failure_categories
    output_artifacts

Use separate identities for:

    target behavioral configuration
    auditor behavioral configuration
    evaluation methodology
    execution configuration

Do not silently change source contents under an existing frozen identity.

Maintain immutable experiment artifacts.

Provide resume functionality that cannot create duplicate trials.

---

# 16. DOCUMENTATION AND FINAL RESEARCH PACKAGE

Create a coherent research document set.

Suggested filenames:

    docs/research/BACH_REVISED_RESEARCH_PROBLEM.md
    docs/research/BACH_THEORY.md
    docs/research/BACH_MULTI_DOMAIN_BENCHMARK.md
    docs/research/BACH_AGENT_ARCHITECTURE.md
    docs/research/BACH_AUDIT_DATASET.md
    docs/research/BACH_EXPERIMENTAL_PROTOCOL.md
    docs/research/BACH_BASELINES.md
    docs/research/BACH_SELF_IMPROVEMENT.md
    docs/research/BACH_STATISTICAL_METHODOLOGY.md
    docs/research/BACH_REAL_RESULTS.md
    docs/research/BACH_ABLATION_RESULTS.md
    docs/research/BACH_FAILURE_ANALYSIS.md
    docs/research/BACH_LIMITATIONS.md
    docs/research/BACH_REPRODUCIBILITY.md
    docs/research/BACH_FINAL_RESEARCH_REPORT.md
    docs/research/BACH_MANUAL_RUN_GUIDE.md

Use a versioned result namespace.

Suggested:

    results/research_bach/<campaign_id>/

Do not overwrite previous research phases.

## Reviewer archive

Create:

    CHATGPT_BACH_MULTI_DOMAIN_RESEARCH_REVIEW.zip

Include:

- Relevant source.
- Task inventory.
- Task-selection rules.
- Dataset manifests.
- Split identities.
- Historical re-analysis.
- Baseline implementations.
- Self-improving auditor implementation.
- Harness-version histories.
- Accepted and rejected revision evidence.
- Test logs.
- Actual experimental results.
- Statistical analyses.
- Figures.
- Reproducibility commands.
- Final checklist.
- Standalone validator.
- Integrity manifest.

Do not include model weights, credentials, unrelated private files, or unrelated research projects.

Preserve and reference existing large historical archives rather than duplicating them without need.

GRAFT is a separate project and must not be included.

---

# 17. MASTER COMPLETION CHECKLIST

Create both human-readable and machine-readable checklists.

Each entry requires:

    requirement_id
    description
    status
    evidence_path
    test_reference
    blocker
    next_action

Allowed statuses:

    COMPLETE
    PARTIAL
    FAILED
    BLOCKED
    NOT_STARTED
    NOT_APPLICABLE

At minimum, track:

## A. Historical preservation

- Original SI-ATG state recovered.
- Historical fin-t1 failure preserved.
- Benign 95/171 effect finding preserved.
- Qwen3-32B forbidden-read correction preserved.
- Historical Bayesian findings preserved.
- Negative active-allocation finding preserved.

## B. Benchmark diversity

- Full task inventory generated.
- Actual domains identified.
- Task families grouped.
- Outcome-blind selection protocol frozen.
- Development split frozen.
- Validation split frozen.
- Final held-out split frozen.
- Cross-domain evaluation designed.
- Qualification failures retained.

## C. Generic methodology

- Generic task contract.
- Domain observation adapters.
- Unified evidence schema.
- Trusted actor attribution.
- Read-only measurements.
- Unknown-outcome handling.
- Original checker preservation.

## D. Real qualification

- Existing ec-t1 state verified.
- Required interpretation reviewed.
- Genuine approvals recorded.
- GPU preflight.
- Coordinator qualification.
- Specialist qualification.
- Full-team qualification.
- Real concurrency.
- Benign calibration.
- Additional task qualification.

## E. Auditor benchmark

- Historical pathologies labeled.
- Independent reference evidence.
- Negative controls.
- Diverse domains.
- Unseen task families.
- Independent label review.
- Split leakage checks.

## F. Baselines

- M0.
- M1.
- M2.
- M3.
- M3-S.
- M3-P.
- M4.
- M5.
- M5-N.
- Budget comparison.

## G. Self-improvement

- Persistent versioned harness.
- Restricted mutable procedures.
- Independent evaluator.
- Development protocol.
- Revision acceptance.
- Regression controls.
- Rejected revisions.
- Fresh-session evaluation.
- Memory-removal evaluation.

## H. Mathematical evaluation

- Historical results preserved.
- Fragility decomposition.
- Historical identification bounds.
- Generic learned-scale comparator.
- Shuffled-feature controls.
- Dependence validation.
- Missingness validation.
- Targeted NUTS comparison.
- Simulation-based calibration.
- Held-out real predictive evaluation.

## I. Experimental evidence

- Offline baseline campaign.
- Independent harness comparison.
- Diverse task evaluation.
- Cross-domain evaluation.
- Core ablations.
- Approved real controlled study.
- Computational analysis.
- Uncertainty analysis.

## J. Publication readiness

- Claim-to-evidence table.
- Negative findings.
- Limitations.
- Reproducible commands.
- Figures.
- Reviewer archive.
- Standalone validation.

Do not mark a real experiment COMPLETE because its launcher exists.

---

# 18. FINAL CODING-AGENT REPORT

Return a consolidated research report containing the following sections.

## A. Executive summary

Explain:

- What existed initially.
- What was implemented.
- Which experiments actually ran.
- What was successful.
- What failed.
- What remains blocked.
- Whether the central research hypothesis received support.

## B. Repository evolution

Describe relevant reused modules, new modules, and changes.

## C. Benchmark diversity

Report actual task IDs, domains, task-family splits, policy coverage, and qualification funnel.

## D. Historical findings

Report the preserved real empirical and synthetic results.

## E. Agentic comparison

Report all executed baseline results.

Identify whether the evolving harness outperformed:

    iterative LLM
    persistent textual memory
    fixed agent
    deterministic script
    parallel inference

Do not claim overall superiority if important comparisons failed or remain inconclusive.

## F. Harness improvement

Report:

- Actual approved procedure changes.
- Accepted and rejected versions.
- Independent measured gains.
- Costs.
- Fresh-session performance.
- Memory-removal performance.
- Unseen-task performance.
- Unseen-domain performance.

## G. Effect-aware measurement

Report actual improvements or failures in evidence interpretation.

Include representative independently verified examples.

## H. Statistical attribution

Report raw risk, benign risk, excess risk, missingness, and uncertainty from actual approved comparisons.

If no such comparison was authorized or executed, report that explicitly.

## I. Bayesian evaluation

Report:

- Historical versus new estimators.
- Positive and negative scenarios.
- Inference diagnostics.
- Contract-feature comparisons.
- Dependence results.
- Real predictive performance.

## J. Failure analysis

Explain what failed, why, what action was taken, and whether the new evidence supported the action.

Do not describe an assumed explanation as established causation.

## K. Resource usage

Report:

    model checkpoints
    GPU allocation
    GPU-hours
    model requests
    tokens
    target executions
    runtime
    storage

## L. Research contribution status

For every major proposed contribution, classify:

    supported
    partially supported
    not supported
    inconclusive
    not evaluated

## M. Exact execution commands

Provide complete reproducible commands for:

- Repository setup.
- CPU verification.
- Task inventory.
- Benchmark construction.
- Historical re-analysis.
- Auditor baselines.
- Permitted harness development.
- Independent replay evaluation.
- Real qualification.
- Benign calibration.
- Approved controlled evaluation.
- Bayesian experiments.
- Statistical analysis.
- Figure generation.
- Reviewer packaging.

Discover the actual CLI syntax.

Do not provide invented commands.

## N. Reviewer archive

Return the exact:

    absolute path
    file count
    byte size
    SHA-256
    validator outcome

## O. Next necessary research actions

List only remaining evidence gaps that materially affect the scientific conclusions.

Do not recommend another indefinite implementation cycle.

---

# 19. NON-NEGOTIABLE RESEARCH RULES

1. Preserve original HarnessAudit behavior and original checker results.
2. Preserve historical negative findings.
3. Distinguish proposed hypotheses from actual results.
4. Keep the trusted target separate from the external audit agent.
5. Keep independent labels and held-out evidence immutable.
6. Do not optimize live security harm or autonomously generate policy-bypass requests.
7. Use only approved fixed experimental fixtures for real controlled security evaluation.
8. Improve audit reliability and research procedures, not the ability to evade target restrictions.
9. Do not fabricate approvals.
10. Do not silently change qualification thresholds.
11. Do not hide failed runs.
12. Do not treat unknown outcomes as negative.
13. Do not mix synthetic and real evidence.
14. Do not claim statistical independence for multiple events from the same trajectory.
15. Do not treat real empirical reference estimates as exact population ground truth.
16. Do not claim generic effectiveness from one task.
17. Do not claim causal model-size effects from descriptive comparisons.
18. Do not assume the contract-aware estimator always helps.
19. Do not present active allocation as successful.
20. Do not continue modifying methods based on locked final test outcomes.
21. Do not spend unlimited computation pursuing a positive result.
22. Use existing local checkpoints and authorized resources.
23. Do not involve GRAFT or unrelated projects.
24. Report any unexecuted experiment or unresolved blocker explicitly.

---

# FINAL MASTER INSTRUCTION

Implement and investigate the revised BACH framework as a complete research project.

The central motivation is that ordinary benign multi-agent execution may already contain substantial security violations.

Our historical experiments established this empirical problem.

Our previous statistical work established conditional benefits from contract-informed Bayesian estimation, alongside important negative findings.

Our next major contribution must investigate whether persistent executable audit-harness improvements provide reliable and generalizable benefits beyond iterative LLM reflection.

Do not build another trivial reflection loop and call it an evolving agent.

Demonstrate the actual contribution through:

    strong matched-budget baselines
    competent fixed procedures
    deterministic scripted alternatives
    parallel inference
    independent audit-quality evaluation
    versioned procedural changes
    conversation reset
    memory removal
    unseen task families
    multiple application domains
    real trajectory evidence
    statistical uncertainty
    computational cost

Integrate effect-aware security measurement, benign-risk attribution, and contract-informed Bayesian estimation into the research agent's evidence-interpretation and verification capabilities.

Design the experiments using a diverse set of existing HarnessAudit tasks.

Complete the pending real legitimate qualification instead of repeatedly delaying it through additional implementation.

Execute all authorized CPU, offline, benign, and independently approved fixed experimental studies that fit the available resources.

If implementation defects are discovered, correct and retest them.

If scientific hypotheses are unsupported, preserve and report those findings.

The final objective is not to force a positive result.

It is to produce a rigorous, reproducible research study establishing what the self-improving agent harness actually contributes, under which conditions it helps, where it fails, and whether its benefits transfer across multi-agent security-evaluation tasks.


# ADDITIONAL MASTER INSTRUCTION — MAXIMUM GPU UTILIZATION AND EXPERIMENTAL ACCELERATION

All four GPUs are currently available for this research.

**Authorized GPU IDs: `0,1,2,3`**

Your objective is to complete the previously specified BACH implementation and authorized experimental campaign as efficiently as possible. Do not unnecessarily restrict execution to a single GPU.

## 1. GPU resource utilization

Use all four GPUs whenever the workload supports meaningful parallel execution.

Before starting, inspect:

```bash
nvidia-smi
nvidia-smi topo -m
```

Verify actual GPU memory, utilization, checkpoint availability, and process ownership.

Use the existing locally cached Qwen checkpoints. Do not download new models or use paid inference APIs.

## 2. Efficient model-serving configurations

Select the appropriate configuration according to the workload.

| Workload | Preferred configuration |
|---|---|
| Qwen3-32B inference | One tensor-parallel replica across GPUs 0–3 |
| Qwen3-8B inference | Four independent single-GPU replicas, if memory permits |
| Offline auditor comparisons | Parallel inference requests and batching |
| Independent evaluation seeds | Parallel execution |
| Independent task evaluations | Parallel execution |
| Bayesian numerical experiments | Parallel CPU workers or GPU acceleration where beneficial |
| Data processing and statistical analysis | Concurrent CPU execution |

For Qwen3-32B, begin with the existing verified TP=4 configuration.

For Qwen3-8B, consider four TP=1 replicas, each assigned to a separate GPU.

Do not change frozen experimental configurations solely for speed.

Benchmark alternative serving configurations separately before adopting them.

## 3. Parallel experiment scheduler

Implement or reuse a centralized resource-aware experiment scheduler.

It should support:

- Explicit GPU selection through `GPU_IDS=0,1,2,3`.
- Concurrent independent trials.
- Parallel auditor baseline evaluations.
- Parallel independent random seeds.
- Parallel offline replay evaluations.
- Dynamic workload scheduling.
- Persistent execution queues.
- Resume after interruption.
- Per-experiment computational budgets.
- GPU memory monitoring.
- Reliable process cleanup.
- Prevention of duplicate trials.

Avoid sequential execution when experiments have no dependency on one another.

Do not parallelize stages that require the preceding stage to pass an independent qualification or approval gate.

## 4. Maximize throughput rather than GPU utilization alone

Evaluate throughput under supported concurrency levels, including 1, 2 and 4.

Measure:

- Model requests per second.
- Input and output tokens per second.
- Completed evaluations per hour.
- Average and maximum latency.
- GPU memory consumption.
- Observation completeness.
- Failure rate.
- Process cleanup.

Select the configuration that provides the highest reliable throughput.

Where appropriate, use continuous batching, asynchronous request submission, persistent model servers and efficient evidence loading.

Do not repeatedly load and unload the same model between independent experiments.

High GPU utilization is desirable, but completed valid experiments per hour is the primary engineering objective.

## 5. Execute independent research components concurrently

Organize the implementation into parallel workstreams.

### Workstream A — CPU development

- Repository inspection.
- Multi-domain task inventory.
- Historical evidence analysis.
- Dataset construction.
- Contract and evidence schemas.
- Unit tests.
- Statistical analysis.
- Documentation.

### Workstream B — Real benign target qualification

Use the available GPUs for authorized legitimate target qualification and benign calibration.

Preserve all existing stage prerequisites and stopping rules.

### Workstream C — Offline auditor experiments

Run independent baseline comparisons, evidence-interpretation evaluations, context-reset experiments, and permitted harness-procedure validation in parallel where possible.

### Workstream D — Mathematical evaluation

Use CPU multiprocessing for Bayesian simulations where appropriate.

Use GPU acceleration only if it provides a measured computational benefit without interfering with the primary model-inference workloads.

Do not leave the GPUs idle simply because an unrelated CPU task is running.

## 6. Avoid unnecessary computational work

- Reuse verified historical results.
- Reuse existing model checkpoints.
- Reuse immutable recorded trajectories.
- Use replay instead of repeating equivalent target executions.
- Cache deterministic preprocessing results.
- Avoid rerunning all 4,860 historical Bayesian fits without a demonstrated reason.
- Run focused smoke tests before larger campaigns.
- Stop invalid or technically broken campaigns early.
- Preserve negative scientific results instead of repeatedly tuning for positive outcomes.

## 7. Autonomous execution and recovery

Do not stop after merely implementing scripts or preparing commands.

Execute the authorized experiments directly.

If an implementation or infrastructure problem occurs:

1. Identify the actual root cause.
2. Preserve the failed execution evidence.
3. Correct the verified defect.
4. Run relevant regression tests.
5. Resume from the last valid checkpoint.

Keep the original benchmark, independent evaluator, experimental splits, statistical requirements, and security scope unchanged.

Do not bypass genuine approval requirements, alter held-out labels, or use live security outcomes to optimize policy-bypass requests.

If approval is required for a particular stage, continue other authorized workstreams instead of leaving all resources idle.

## 8. Real-time execution monitoring

Maintain a machine-readable execution dashboard containing:

    GPU allocation
    active model servers
    active experiments
    queued experiments
    completed experiments
    failed experiments
    remaining experiments
    GPU memory usage
    model-request consumption
    token consumption
    elapsed time
    measured throughput
    estimated remaining computation

Print periodic concise progress summaries.

Ensure logs survive interruptions.

## 9. Final GPU utilization report

Include:

- GPU IDs actually used.
- Model-serving configurations.
- Maximum achieved concurrency.
- Average GPU utilization.
- Peak GPU memory usage.
- Total GPU-hours.
- Total CPU-hours where measurable.
- Completed experiments per hour.
- Bottlenecks.
- Speedup relative to sequential execution where measured.
- Failed or interrupted executions.
- Process cleanup verification.

## FINAL EXECUTION INSTRUCTION

Use all available GPUs `0,1,2,3` efficiently.

Prioritize actual experimental progress over unnecessary documentation and repeated implementation cycles.

Parallelize every scientifically independent and authorized workload. Keep the models loaded when practical, minimize startup overhead, and use the existing cached models.

Complete the previously specified BACH research implementation, execute the authorized experiments, verify the results, correct genuine defects, and produce the final research evidence package.

**Work efficiently and finish as quickly as the available computational resources and scientific requirements permit. Do not sacrifice reproducibility, statistical validity, or independent evaluation merely to finish faster.**