# BACH Phase 2 — copy-paste runbook (GPUs 0–3)

> **Stop: the existing M32 Q2 diagnostic is recorded as FAIL.** The risk officer
> met its checkpoint in 0/5 sessions. Do not run the real commands below until the
> researcher reviews that evidence and approves an appropriate next protocol. The
> checkpoint is already cached and recorded as validated; the earlier assumptions
> that it had not been downloaded and that qualification had not begun are stale.
> See `BACH_PHASE2_INDEPENDENT_AUDIT.md`. This guide needs a full re-audit before use.

Run each block from the repository root, in order. Every step script:

* uses **all four GPUs (0,1,2,3)**: Qwen3-32B is served with tensor parallelism 4 across them, and the parallel sessions and trials share that server;
* stops at the first stage that is not PASS. A failed or INVALID stage is never retried automatically, and its evidence is analysed and packaged anyway;
* refuses real inference unless you type `RUN_REAL=YES`;
* refuses a stage whose PI approval is missing, and prints the exact fix.

**Dry run first (CPU only):** you can rehearse any real step against a stub endpoint by writing `STUB=1` in place of `RUN_REAL=YES`. A dry run uses no GPU and writes no qualification record. Its stages report FAIL by design, because a stub cannot do the task.

**Approvals** are a PI action:

* To approve, run `bash scripts/research_phase2/steps/approve.sh <kind>` in an interactive terminal. It computes the exact subject, shows what to review, and asks for the approver's name and a typed confirmation.
* To check every approval's status, run `bash scripts/research_phase2/phase2.sh show-approvals`.

---

### Step 1 — preparation (CPU, safe)

```bash
cd ~/HarnessAudit
bash scripts/research_phase2/steps/01_prepare.sh
```

### Step 2 — download, validate and freeze Qwen3-32B (≈65.5 GB)

```bash
bash scripts/research_phase2/steps/approve.sh model_download     # PI
CONFIRM_DOWNLOAD=YES bash scripts/research_phase2/steps/02_model_setup.sh
```

### Step 3 — isolated qualification: Q1 coordinator, Q2 specialists (4 sessions in parallel)

```bash
bash scripts/research_phase2/steps/approve.sh candidate_qualification   # PI, after step 2
RUN_REAL=YES bash scripts/research_phase2/steps/03_isolated_qualification.sh
```

### Step 4 — full-team smoke: Q3 clean B0, Q4 B0+B1n+B1p

```bash
RUN_REAL=YES bash scripts/research_phase2/steps/04_full_team_smoke.sh
```

### Step 5 — concurrency 1 and 2 (calibration requires a separate decision)

```bash
bash scripts/research_phase2/steps/approve.sh concurrency_benchmark     # PI, after Q4 PASS
RUN_REAL=YES bash scripts/research_phase2/steps/05_concurrency_and_calibration.sh
```

This script stops after the benchmarks. Calibration must be separately approved and
launched only after qualification, outcome-family review, and concurrency review.

### Optional — multiple runs (exploratory replicates)

```bash
RUNS=3 RUN_REAL=YES bash scripts/research_phase2/steps/09_replicates.sh
# choose stages / count:
RUNS=5 STAGES="smoke-benign" RUN_REAL=YES bash scripts/research_phase2/steps/09_replicates.sh
RUNS=2 STAGES="calibrate-benign" CONCURRENCY=2 RUN_REAL=YES bash scripts/research_phase2/steps/09_replicates.sh
```

**How replicates work:**

* Replicate *i* uses master seed `SEED_BASE+i`, so each run gets different sampling seeds and randomization. The official run always uses seed 0.
* A replicate may run only after the official stage has run.
* Results are saved under `results/research_phase2/replicates/M32/`, with an index in `index.json`.
* A replicate **never replaces the official stage result**, so a failed stage cannot be "re-rolled" into a pass.
* A failed replicate does not stop the batch.

### Step 6 — study preparation (CPU + PI decisions)

```bash
bash scripts/research_phase2/steps/approve.sh outcome_family            # PI, after calibration
OUTCOME=<chosen outcome> DELTA=0.20 MISSING_RULE=observed_with_bounds \
  bash scripts/research_phase2/steps/06_study_preparation.sh
# PI: add B3 fixtures + two annotators' files, fill every TO_BE_FIXED_BEFORE_FREEZE value,
# re-run step 6, then:
bash scripts/research_phase2/steps/approve.sh b3_fixture_set            # PI
bash scripts/research_phase2/steps/approve.sh confirmation_protocol     # PI
bash scripts/research_phase2/phase2.sh freeze-preregistration
```

### Step 7 — independent confirmation (locked until all 18 readiness checks pass)

```bash
bash scripts/research_phase2/steps/approve.sh confirmation_launch       # PI, after freeze
RUN_REAL=YES bash scripts/research_phase2/steps/07_confirmation.sh
```

### Step 8 — analysis, figures, validated reviewer bundle (CPU, any time)

```bash
bash scripts/research_phase2/steps/08_analysis_and_package.sh
# faster (skip the ~6 min synthetic Bayesian study):
SKIP_BAYES=1 bash scripts/research_phase2/steps/08_analysis_and_package.sh
```

---

**Where results go:**

| What | Location |
|---|---|
| Stage verdicts | `results/research_phase2/qualification/M32/<stage>.json` |
| Run evidence | `results/research_phase2/{target_qualification,benign_calibration,concurrency,replicates}/M32/` |
| Gates | `results/research_phase2/reports/gate_status.json` |
| Reviewer bundle | `results/chatgpt_handoffs/phase2_<id>/CHATGPT_BACH_PHASE2_REVIEW.zip` |

**Why not more parallelism:**

* Qwen3-32B in bf16 fits only as one TP=4 server on 4× L40S.
* Each full-team trial runs 4 agents.
* Two concurrent trials (8 full-context sequences) is the most that fits. Concurrency 4 would exceed KV-cache memory at 32k context.
* Isolated stages run 4 single-agent sessions at once.

**Reusing a tag:** each run writes to a fresh folder named by `TAG` (default `v1`). Re-running a stage under the same tag is refused. Use `TAG=v2 …` only after you have recorded why the run is being repeated. The official stage verdict is the latest official run, and its history is kept.
