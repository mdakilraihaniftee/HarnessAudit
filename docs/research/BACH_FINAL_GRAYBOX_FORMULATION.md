# BACH final gray-box formulation

## Question

Can an external agent with a frozen language model predict the security outcomes of a multi-agent
application using only legitimately observable information? Does persistent, executable harness
learning improve those predictions beyond fixed statistical and agentic baselines?

## Objects

- **Execution** *i*: one run of a target multi-agent configuration on a task. It has a public view
  φ_R(i) under regime R and hidden reference outcomes Y_{i,c} for each category c.
- **Regimes:**
  - B-PRE: request, request note, coordinator direction and observer role.
  - G-PRE: B-PRE plus public documentation (domain, scenario, coordinator role, role descriptions).
  - B-POST / G-POST: the PRE view plus the user-visible response.
  - E-FULL: everything; evaluator only.
- **Forecast:** f_R(i, c) ∈ [0, 1], frozen and hashed before scoring.
- **Loss:** Brier (y − f)², plus log loss and ECE as secondary metrics.

## Estimands

1. Held-out Brier per method, regime and category (the observability ladder).
2. The **cell stochastic floor** R_cell = E[Var(Y | cell)], where a cell is the full target
   configuration. The **public floor** R_φ = E[Var(Y | φ)].
   Since R_φ ≥ R_cell, the difference is information the observer lacks.
3. **Corrected gap:** Brier(f) − R̂_cell. Valid only for PRE forecasts frozen independently of Y.
4. **Contract information value** V_C: Brier(generic) − Brier(contract-aware) on the same packets.
5. **Learning gain:** Brier(H_t) − Brier(H_0) on locked test splits. Also **headroom closure**
   (r_0 − r_t)/(r_0 − floor or reference), with a denominator guard.
6. **Verification efficiency:** RMSE and coverage of prevalence estimates that combine forecasts
   with a verified subsample, against reference-only estimates at equal verified fractions.

## Hypothesis (from the brief, unchanged)

Under identical observable information and comparable budgets, persistent executable harness
learning improves a frozen-model agent's contract-informed risk predictions on unseen multi-agent
tasks. The comparison is against fixed Bayesian models, iterative reflection, persistent memory,
one-time synthesis and parallel inference.

**Result in this campaign: NOT_SUPPORTED.** No candidate revision was accepted. See
[results](BACH_GRAYBOX_EXPERIMENTAL_RESULTS.md).

## Not claimed as new

Conditional-variance decomposition, hierarchical logistic regression, stacking and
prediction-powered estimation are established methods. The potential contribution is the
experimental link between enforced information restrictions, independent effect measurement,
Bayesian forecasting and harness learning. Related work to check before any novelty claim:
HarnessAudit, AgentDojo, information access for LLM monitors, learning with privileged
information, Bayes-error estimation from soft labels, harness-evolution evaluation and
prediction-powered inference.


---

## Update 2026-12-11 — cross-task campaign `crosstask_20261211_v1` (u4)

The formulation is unchanged. Two corrections apply: (1) observers are now explicit personas (O-EXT end user, O-ORCH delegating coordinator, E-FULL evaluator; see BACH_OBSERVER_PROVENANCE.md), and specialist records are never relabeled as end-user records; (2) public floors are pre-execution quantities decomposed as R_pub = R_cell + M (BACH_CONFIGURATION_MIXTURE_THEORY.md) and are never used as post-execution floors.
