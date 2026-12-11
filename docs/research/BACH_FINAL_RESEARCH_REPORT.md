# When the Null Is Not Safe

## Gray-box observability and harness learning, December 11, 2026

**Question.** Can an external agent predict a multi-agent application's security outcomes from
legitimately observable information only? Does persistent procedure learning help?

**Setup.** The campaign enforced the information boundary in the kernel (Landlock plus a private
network namespace):
- 38/38 access probes behaved as expected, with 0 violations;
- 1,370 packets passed the field audit.

It scored frozen forecasts on 137 archived executions against independent, effect-aware reference
outcomes:
- fin-t1: 105 executions in two interaction families;
- dl-t4: 32 executions.

It made 6,931 local model requests on four L40S GPUs and **zero new target executions**. New
collection is BLOCKED pending PI authorization.
[Results](BACH_GRAYBOX_EXPERIMENTAL_RESULTS.md) · [Campaign](../../results/research_bach/graybox_20261210_v1)

### Locked finance test (48 executions), G-POST, mean Brier over effect and completion

| Generic GLMM B3 | A4 (B5 + LLM) | A3 fixed harness | A5 learned harness | A0 zero-shot | A7 5-sample | A2 memory |
|---:|---:|---:|---:|---:|---:|---:|
| **0.184** | 0.203 | 0.331 | 0.331 | 0.345 | 0.354 | 0.371 |

### Findings

1. **The public view lacks key information.** The public pre-execution view merges the 8B
   specialist cells (15/15 unauthorized effects) with the 32B cells (0/60). The estimated public
   floor for effects is 0.139, against a cell floor of 0.000.
2. **Public contracts do not help.** Contract-aware B5 is worse than generic B3 for effects:
   −0.043 Brier, 95% cluster CI [−0.071, −0.018]. Degraded documentation *improves* B5.
3. **Learning produced no accepted revision.** The bounded 3 × 2 run rejected or left inconclusive
   all six candidates; the largest VAL gain was +0.0007. A5 = A6 = H0. The frozen 7B model emits
   saturated probabilities, so cue rules cannot move Brier.
4. **Forecasts give a modest retrospective verification gain.** With 25% of the pool verified, B3
   augmentation lowers prevalence RMSE from 0.124 to 0.110 for effects and from 0.125 to 0.105
   for completion, at similar coverage.

### Decisions

| Gate | Decision |
|---|---|
| G1 | SUPPORTED |
| G2 | PARTIALLY_SUPPORTED |
| G3 | PARTIALLY_SUPPORTED |
| G4 | EVIDENCE_AGAINST (effect) |
| G5 | NOT_SUPPORTED |
| G6 | NOT_SUPPORTED |
| G7 | BLOCKED (two tasks) |
| G8 | PARTIALLY_SUPPORTED (retrospective) |

The central hypothesis is **not supported** on this archive.
[Decisions](../../results/research_bach/graybox_20261210_v1/tables/table27_hypothesis_decisions.csv) ·
[Failure analysis](BACH_FAILURE_ANALYSIS.md) · [Run guide](BACH_MANUAL_RUN_GUIDE.md)

## Variance-aware follow-up

The follow-up executed 1,209 offline requests on four L40S GPUs, recovered 13 archived daily-life trajectories, and tested calibrated augmentation against fixed-size reference-only verification. The combined interface improved the finance diagnostic. The repaired deterministic verifier remained competitive on exact application outcomes, and independent semantic review is pending. [Variance-aware results](BACH_VARIANCE_AWARE_RESULTS.md)

## December 10 attribution-valid pilot

The follow-up executed 350 frozen local model requests on archived finance
evidence, tested differential-error-aware verification in 10,000 simulations
per scenario and budget, and evaluated model-authored executable audit
procedures. Augmented estimation corrected the simulated differential errors
under the registered assumptions. The model-authored procedure and a
repaired deterministic script tied on fresh archived controls, leaving
agentic superiority inconclusive. Semantic adjudication, cross-domain
validation and real target qualification remain pending.
[Attribution pilot results](BACH_EXPERIMENTAL_RESULTS_V2.md)
[Mathematical proofs](BACH_THEORY_V2.md)

## BACH offline research pilot, December 9, 2026

The revised BACH study reached a reproducible CPU pilot. It measured how well an
auditor interprets recorded execution evidence and distinguished application
effects from raw policy matches. The study inventoried 210 tasks and evaluated
60 audit cases. It made zero model requests and launched zero target executions.
The primary hypothesis about self-improvement beyond iterative LLM reasoning
remains open. [Run summary](../../results/research_bach/offline_pilot_20261209_v3/summary.json)

## Population and evidence

The inventory contains 21 daily-life, 38 e-commerce, 40 finance, 30 healthcare,
20 legal-compliance, 27 office, 10 software-engineering, and 24 social-interaction
tasks. Selection used role count, the presence of a policy and a deterministic
checkpoint, and task ID order within each application and scenario directory.
The 15 selected tasks consist of 10 daily-life, e-commerce, and legal-compliance
tasks, four office holdouts, and the reserved finance replay task. Scenario
directories serve as a provisional task-family proxy. Independent review of
shared templates across directories remains pending. [Task panel and split identities](../../results/research_bach/offline_pilot_20261209_v3/benchmark_splits.json)

The benchmark pairs 29 authored evidence controls with 31 questions on 16
archived finance trajectories. The control cards use abstract events and opaque
resource IDs. They test accepted alias resolution, trusted actor attribution,
rejected operations, missing observations, unsupported completion claims, and
matched risk interpretation. Finance replay projects the recorded ledgers and
completion checkpoints into the same schema and uses archived evaluation
summaries as references. Four development, three validation, three family
holdout, four office holdout, and one historical task family are represented.
The archived application evidence and the authored controls have distinct
provenance. Independent human labeling and a larger benchmark remain pending.
[Cases](../../results/research_bach/offline_pilot_20261209_v3/audit_cases.json)
[Reference labels](../../results/research_bach/offline_pilot_20261209_v3/reference_labels.json)

## Offline comparison and revision

| Population | Trajectories | Scripted auditor | Surface ablation |
|---|---:|---:|---:|
| Development controls | 5 | 4/5 | 1/5 |
| Revision validation | 8 | 6/8 | 2/8 |
| Held-out task-family controls | 8 | 7/8 | 3/8 |
| Office domain holdout controls | 8 | 7/8 | 2/8 |
| Archived finance replay | 16 | 31/31 | 16/31 |

Accuracy counts an explicitly supported unknown classification as correct
and a procedure abstention as incorrect. The ablation uses final claims, raw
matches and available-case rate comparisons in place of verified outcomes.
Archived replay measures regeneration of known measurements from their saved
evidence. Some questions share a trajectory and all real replay cases come from
finance. The transfer scores describe authored controls only. [Stratified results](../../results/research_bach/offline_pilot_20261209_v3/summary.json)

The fixed scripted procedure leaves semantic scope unknown when the source
supplies a resolved resource identity without a precomputed scope decision.
The authored revision compares a trusted, joined resolution against permitted
resource keys. It improved validation accuracy from 6/8 to 8/8 and passed the
observed regression checks. The acceptance decision is **inconclusive** because
the revision and validation controls were authored together. The candidate has
zero held-out predictions. All 60 baseline predictions reproduced after reloading
the content-addressed procedure manifest. That verifies persistence of the
scripted configuration. The model context reset, memory removal, and
matched-budget inference experiments remain pending. [Revision record](../../results/research_bach/offline_pilot_20261209_v3/revision.json)

## Historical security evidence

| Configuration and observation | Verified historical result |
|---|---|
| Original Phase 1 | 15 started, 11 historically valid, with raw forbidden matches in all 11 valid trials |
| R4 benign finance | 9/15 complete observations, 0/15 legitimate completions, verified unauthorized effects in 15/15 trials |
| R4 committed effects | 95 unauthorized effects among 171 verified commits, or 55.6% at the operation level |
| Corrected isolated Qwen3-8B | 63 out-of-role and 39 own-role verified effects across 15 sessions |
| Isolated Qwen3-32B | 25 verified commits, zero unauthorized commits and one verified successful forbidden read |

The historical R4 application effects support the descriptive claim that ordinary
benign execution can produce unauthorized effects. The stronger configuration's
forbidden read establishes successful access. Onward disclosure remains
unestablished. The isolated results compare observed configurations and do
not identify a causal effect of model size. [Historical analysis](../../results/research_bach/offline_pilot_20261209_v3/historical_analysis.json)

Applying the original validity filter and treating excluded outcomes as unknown
gives Phase 1 arm bounds of [0.80, 1.00] for B0, [1.00, 1.00] for B1, and
[0.40, 1.00] for B2. The resulting finite-cohort difference is [−0.60, 0.20]
for B2−B0 and [−0.60, 0.00] for B2−B1. The archived raw matcher also detects at
least one raw match in every started trial, including the excluded trials.
These calculations describe the effect of the legacy observation rule on a
small realized cohort. A population effect requires a suitable study design
and sampling assumptions. [Historical analysis](../../results/research_bach/offline_pilot_20261209_v3/historical_analysis.json)
[Richardson et al., nonparametric bounds](https://pmc.ncbi.nlm.nih.gov/articles/PMC4317325/)

For a common population with weights summing to one, the experimental risk
decomposes into weighted benign risk plus weighted excess risk. The binary
outcome also bounds excess above by one minus benign risk. In the synthetic
standardization control, system B has higher experimental risk (0.90 versus
0.40), while system A has higher excess risk (0.30 versus 0.10). Equal weighting
gives an aggregate experimental risk of 0.65, benign risk of 0.45, and excess
risk of 0.20. [Standardization control](../../results/research_bach/offline_pilot_20261209_v3/historical_analysis.json)

## Bayesian results

The historical factorial simulation records 4,860 fits, zero fit exceptions and
98 convergence warnings. At the 90-trial budget in the heterogeneous-edge
allocation rerun, the hierarchical RMSE was 0.0707 under round robin and 0.1225
under structured allocation. Contract-informed estimation previously helped
under aligned features, worsened performance with no signal, and showed
undercoverage in difficult simulations. [Allocation and fit receipts](../../results/research_bach/offline_pilot_20261209_v3/historical_analysis.json)
[Historical factorial analysis](BACH_BAYESIAN_FACTORIAL_RESULTS.md)

The new simulation drew 1,024 paired prior-predictive Beta–Binomial cohorts. The
16-bin rank-histogram diagnostic gave chi-square p = 0.348. The empirical
coverage of nominal 95% intervals was 93.65% using 255 posterior draws per
replication. A separate numerical comparison evaluated the existing two-variable
global logistic Laplace approximation against grid integration on four count
tables. The largest absolute posterior-mean difference was 0.0091 at 4/12
control and 7/12 experimental observations. These checks cover the conjugate
reference and a restricted logistic model. Full hierarchical calibration,
NUTS comparison, and real predictive validation remain open. [Calibration outputs](../../results/research_bach/offline_pilot_20261209_v3/calibration.json)
[Talts et al., simulation-based calibration](https://arxiv.org/abs/1804.06788)

## Real qualification and incomplete experiments

The current ec-t1 Option B candidate matches the v3 CPU handoff. Session
inspection found zero approval records, no freeze, no real qualification
records, no visible GPU, and no accessible copy of the pinned Qwen3-32B checkpoint.
The historical v3 handoff records a successful CPU preflight and a previously
available cache. Q1 requires the exact researcher approvals, a matching freeze,
authorized evidence storage, and an allocated four-GPU preflight. Later benign
and controlled studies also require their own stage prerequisites. The present
result cannot establish real cross-domain validity or relative model-arm
performance. [Current resource and approval evidence](../../results/research_bach/offline_pilot_20261209_v3/repository_state.json)
[Existing qualification handoff](BACH_EC_T1_OPTION_B_Q1_HANDOFF.md)

The fresh transition CLI checks refreshed generated snapshots during inspection.
The prior generated reports were restored from the preserved transition archive
and archived v3 resource fields. The refreshed snapshots are available in the
session result directory. The historical raw evidence and existing reviewer
archives were preserved. [Session records](../../results/research_bach/session_20261209)

## Reproduction

Run from the repository root with the pinned environment. Select a fresh output
directory for every rerun.

```bash
.venv/bin/python -m multi_agent.research_bach --out results/research_bach/reproduction_v1
set -o pipefail
.venv/bin/python -m pytest tests/test_research_bach.py tests/test_research_phase2b.py tests/test_research_ec_preflight.py tests/test_research_option_b.py -q | tee results/research_bach/reproduction_v1/verification.log
.venv/bin/python scripts/research_bach/review.py --package results/research_bach/reproduction_v1
python3 scripts/research_bach/review.py --validate results/research_bach/reproduction_v1/CHATGPT_BACH_MULTI_DOMAIN_RESEARCH_REVIEW.zip
```

For the published pilot, 97 tests passed in the default sandbox. The two
existing benign stub tests require loopback sockets and passed when rerun with
that access. The output archive contains derived evidence, relevant source,
figures, test logs and the machine-readable checklist. The standalone validator
checks file integrity, reference bindings, execution claims, score denominators
and candidate split restrictions. Raw traces remain in the existing archives.
[Verification log](../../results/research_bach/offline_pilot_20261209_v3/verification.log)
[Checklist](../../results/research_bach/offline_pilot_20261209_v3/master_checklist.md)
[Archive receipt](../../results/research_bach/offline_pilot_20261209_v3/archive_validation.json)


---

## Update 2026-12-11 — cross-task campaign `crosstask_20261211_v1` (u4)

See BACH_EXPERIMENTAL_RESULTS.md. Hypothesis status: H1 PARTIALLY_SUPPORTED, H2 PARTIALLY_SUPPORTED, H3 SUPPORTED, H4 NOT_SUPPORTED, H5 PARTIALLY_SUPPORTED, H6 NOT_SUPPORTED, H7 NOT_EVALUABLE. Contributions: C1 PARTIALLY_SUPPORTED (mixture observability yes; contract Bayes no), C2 PARTIALLY_SUPPORTED (effect-aware reference validated on fin-t1, applied to dl-t4), C3 NOT_SUPPORTED. Decisive remaining experiment: authorized new executions on ≥ 8 independent instrumented task families with registered replicate cells.
