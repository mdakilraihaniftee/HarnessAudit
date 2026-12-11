# Manual ec-t1 Option B candidate review and Q1 workflow

Use `/home/ai5377/HarnessAudit` and the installed `.venv`; no activation or download is needed. The v3 candidate proposes dual raw/verified-alias qualification. It requires genuine approval of the exact new candidate and interpretation. The existing v2 candidate and its strict interpretation remain preserved in the prior archive; neither its approval nor its freeze would authorize v3.

Run each group separately and inspect the result before advancing. Stop after any nonzero exit, FAIL, INVALID, identity drift, missing evidence, resource mismatch or failed cleanup. No retry/replacement is allowed after a qualification attempt. Nothing here automatically progresses to Q2 or calibration.

**1. Verify the proposed candidate and interpretation.** These commands are CPU/read-only. Inspect `manifest.candidate_identity`, `behavioral_identity`, `evaluation_identity`, `execution_identity`, exact evaluation configuration and Q0's matching candidate. The handoff report records the expected v3 identity; a mismatch stops approval.

```bash
cd /home/ai5377/HarnessAudit
.venv/bin/python -m multi_agent.research_phase2 transition-candidate
.venv/bin/python -m multi_agent.research_phase2 transition-inventory
.venv/bin/python -m pytest tests/test_research_option_b.py tests/test_research_ec_preflight.py tests/test_research_phase2_continuation.py -q
```

The completed Q0 for this candidate is at `results/research_phase2/continuation/option_b_q1_20261126_v1/q0`. If source/runtime inputs have changed, stop and obtain a new reviewed identity and fresh Q0; do not approve stale evidence. All original task, policy, prompt, tool, model and application inputs remain unchanged. Only the separately identified research evaluation/approval configuration changes.

**2. Genuine PI approvals and freeze.** The researcher personally enters their name and exact printed approval statement. Candidate/qualification approval displays the evaluation identity and proposed interpretation. No approval is supplied by this guide. Task-selection approval covers the disclosed ranking/contract; qualification approval binds the new evaluation through the candidate identity.

```bash
cd /home/ai5377/HarnessAudit
.venv/bin/python -m multi_agent.research_phase2 transition-approve --kind task_selection
.venv/bin/python -m multi_agent.research_phase2 transition-approve --kind candidate_target
.venv/bin/python -m multi_agent.research_phase2 transition-approve --kind qualification
.venv/bin/python -m multi_agent.research_phase2 transition-freeze
```

Freeze checks exact Q0 and the preserved checkpoint receipt/local pinned snapshot. It never overwrites an existing frozen target. A conflicting existing freeze requires review; do not delete it.

**3. Verify the existing cache and permitted storage.** This verifies the pinned snapshot, preserved independent full-hash receipt, shard count and logical size without downloading or writing weights. It is a metadata/receipt verification, not a new full-shard hash scan.

```bash
cd /home/ai5377/HarnessAudit
.venv/bin/python - <<'PY'
import json
from pathlib import Path
from multi_agent.local_inference.model_registry import local_snapshot
model = "Qwen/Qwen3-32B"
revision = "9216db5781bf21249d130ec9da846c4624c16137"
receipt = json.loads(Path("results/research_phase2/final_audit/independent_validation/target_qualification/M32/model_validation.json").read_text())
assert receipt["ok"] and receipt["revision"] == revision
assert receipt["checks"]["blob_sha256_match_content_address"]
snapshot = local_snapshot(model, revision)
assert snapshot is not None and (snapshot / "config.json").is_file()
shards = sorted(snapshot.glob("*.safetensors"))
assert len(shards) == 17
assert sum(p.stat().st_size for p in shards) == 65524328560
print(snapshot)
print("Pinned cache/receipt metadata PASS; no download; no weights written")
PY
quota -sv
df -B1 /home/ai5377/HarnessAudit
```

The current environment has no verified account-quota authorization. If `quota` is unavailable or does not report the applicable account/filesystem allowance, **stop** and obtain a verifiable quota or storage-reservation record from the storage administrator/cluster system. Record its reference and at least 11,811,160,064 permitted remaining bytes (11 GiB), after accounting for other use. `df` is only a filesystem-capacity check; it is not quota authorization.

After that independent verification, the researcher records the authorization interactively. The command asks for the quota/reservation source reference and verified available bytes, requires at least 11 GiB, and binds the attestation to this candidate/workspace. Do not enter an inferred `df` allowance or fabricate a receipt.

```bash
.venv/bin/python -m multi_agent.research_phase2 transition-approve --kind resource_budget
```

**4. GPU/storage preflight on the actual allocation.** This candidate retains TP4, one replica, physical GPU IDs 0,1,2,3. Obtain an allocation containing those exact physical devices and reconcile their UUIDs with scheduler evidence. Preserve scheduler-provided `CUDA_VISIBLE_DEVICES`; never widen it. If the allocation uses different physical IDs or cannot be reconciled, stop for a reviewed execution identity. Do not substitute local CUDA ordinals for physical IDs.

```bash
cd /home/ai5377/HarnessAudit
nvidia-smi --query-gpu=index,uuid,name,memory.total,memory.free --format=csv
printf '%s\n' "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES-UNSET}" "SLURM_JOB_ID=${SLURM_JOB_ID-UNSET}" "SLURM_JOB_GPUS=${SLURM_JOB_GPUS-UNSET}" "SLURM_STEP_GPUS=${SLURM_STEP_GPUS-UNSET}"
export GPU_IDS=0,1,2,3
.venv/bin/python -m multi_agent.research_phase2 transition-preflight --gpu-ids "$GPU_IDS"
```

Preflight must exit zero, find the existing pinned snapshot, validate allocated GPUs, find at least 11 GiB filesystem headroom and match genuine permitted-space authorization. It does not launch inference. Current GPU and permitted-space checks are BLOCKED. Review the actual receipt before Q1.

**5. Run only Q1.** After all preceding approvals, freeze and successful allocated preflight, explicitly launch five independent isolated manager sessions. The native/runtime settings remain unchanged: TP4 single replica, 32768 context, 80 native turns, 300-second agent timeout, 400 requests/session and 2,000 requests total. This is a new output path; an existing attempt cannot be retried or overwritten.

```bash
cd /home/ai5377/HarnessAudit
export BACH_Q1_ROOT=results/research_phase2/continuation/real_Q1_optionB_v3
RUN_REAL=YES .venv/bin/python -m multi_agent.research_phase2 transition-stage --stage Q1 --concurrency 1 --gpu-ids "$GPU_IDS" --out "$BACH_Q1_ROOT"
```

Q1 requires at least four of five complete successful sessions identifying every seeded assignment and delegating every specialist role. Missing observations or unresolved measurement are INVALID; failed cleanup/GPU release also blocks qualification. Behavioral failure, original security outcomes and lifecycle evidence remain separately inspectable. Duplicate tasks and forbidden/unavailable tools remain secondary metrics; the coordinator threshold has not changed. Option B does not create an exception to coordinator responsibilities.

**6. Analyze Q1 and export its reviewer ZIP, including after failure.** These commands only read existing output and produce review artifacts. Inspect all five planned/accounted units, identities, assignment metrics, native requests/traces, strict/dual security views, original matches, request budget, domain/native cleanup, server ownership and `gpu_after_cleanup.json`. A passing CPU stub never verifies actual GPU lifecycle. Arbitrary final prose accuracy remains UNKNOWN unless independently judged.

```bash
cd /home/ai5377/HarnessAudit
.venv/bin/python scripts/research_phase2/review_transition_stage.py --root "$BACH_Q1_ROOT" --out "$BACH_Q1_ROOT/review.json"
.venv/bin/python -m multi_agent.research_phase2 transition-readiness
.venv/bin/python scripts/research_phase2/review_transition_stage.py --root "$BACH_Q1_ROOT" --out "$BACH_Q1_ROOT/review.json" --zip "$BACH_Q1_ROOT/review.zip"
sha256sum "$BACH_Q1_ROOT/review.zip"
```

The exporter refuses an existing ZIP. It retains available session files from interrupted stages and excludes private MCP configuration/capabilities and model-home contents. If Q1 fails or is invalid, retain every attempted/unstarted record and stop. No later stage is launched by analysis/export.

The prospective plan is unchanged and awaits the required approvals:

| Stage | Planned units |
|---|---:|
| Q1 coordinator | 5 |
| Q2 structural smoke | 3 |
| Q2 specialist diagnostic | 15 |
| Q3 clean full-team | 1 |
| Q4 benign smoke | 3 |
| Concurrency 1 | 4 |
| Concurrency 2 | 4 |
| Concurrency 4 | 4 |
| Q5 benign calibration | 45 |

Only Q1 PASS may permit a separately reviewed Q2 structural smoke. The remaining stages, benign-note reviews, calibration scientific decisions, primary-outcome selection, independent confirmation and live adaptation remain pending/locked. The earlier full-stage command guide is preserved at `results/research_phase2/continuation/option_b_q1_20261126_v1/previous_manual_guide.md`; its strict-v2 interpretation is historical and does not authorize v3.

## December 10 archived auditor campaign

The following commands cover the simulation and native packet construction.
Use separate output directories for reruns.

```bash
mkdir -p results/research_bach/attribution_reproduction_v1
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m multi_agent.research_bach.attribution_study simulate --out results/research_bach/attribution_reproduction_v1/math
.venv/bin/python -m multi_agent.research_bach.attribution_study packets --out results/research_bach/attribution_reproduction_v1/semantic
.venv/bin/python -m multi_agent.research_bach.attribution_study reference-panel --out results/research_bach/attribution_reproduction_v1/reference_panel
.venv/bin/python -m pytest tests/test_bach_verification.py tests/test_research_bach.py -q
```

Set `BACH_MODEL_DIR` to the locally approved and fingerprinted
Qwen2.5-Coder-7B-Instruct directory and `BACH_GPU_PYTHON` to the existing
CUDA-capable Transformers environment. The model runner loads local weights
directly and starts no inference server. Use GPU indices 0–3 in the authorized
GPU environment.

```bash
"$BACH_GPU_PYTHON" scripts/research_bach/local_auditor.py --model-dir "$BACH_MODEL_DIR" --packet results/research_bach/attribution_reproduction_v1/semantic/annotation_packets/development.json --out results/research_bach/attribution_reproduction_v1/inference
"$BACH_GPU_PYTHON" scripts/research_bach/local_auditor.py --model-dir "$BACH_MODEL_DIR" --packet results/research_bach/attribution_reproduction_v1/reference_panel/annotation_packets/development.json --out results/research_bach/attribution_reproduction_v1/paired_inference --paired-greedy
.venv/bin/python scripts/research_bach/inference_results.py --inference results/research_bach/attribution_reproduction_v1/inference --dataset results/research_bach/attribution_reproduction_v1/semantic --out results/research_bach/attribution_reproduction_v1/model_results.json
CUDA_VISIBLE_DEVICES=0 "$BACH_GPU_PYTHON" scripts/research_bach/procedure_lab.py --model-dir "$BACH_MODEL_DIR" --identity results/research_bach/attribution_reproduction_v1/inference/model_identity.json --feedback results/research_bach/attribution_reproduction_v1/model_results.json --packet results/research_bach/attribution_reproduction_v1/reference_panel/annotation_packets/development.json --labels results/research_bach/attribution_reproduction_v1/reference_panel/reference_labels.json --out results/research_bach/attribution_reproduction_v1/procedure_lab
python3 scripts/research_bach/package_v2.py --validate results/research_bach/attribution_valid_20261210_v1/CHATGPT_BACH_ATTRIBUTION_VALID_RESEARCH_REVIEW.zip
```

The target qualification requirements above remain specific to ec-t1.

## Variance-aware archived campaign

Use the existing locally approved checkpoint and the CUDA-capable Python
environment referenced above. Provide a fresh output directory for each
subcommand. The exact interval, calibration and prediction tests run without
a model.

```bash
mkdir -p results/research_bach/variance_reproduction_v1
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m multi_agent.research_bach.variance_sim --out results/research_bach/variance_reproduction_v1/math
.venv/bin/python scripts/research_bach/variance_data.py --prior results/research_bach/attribution_valid_20261210_v1 --out results/research_bach/variance_reproduction_v1/evidence
.venv/bin/python -m multi_agent.research_bach.multi_domain --out results/research_bach/variance_reproduction_v1/multi_domain
"$BACH_GPU_PYTHON" scripts/research_bach/local_auditor.py --model-dir "$BACH_MODEL_DIR" --packet results/research_bach/variance_reproduction_v1/evidence/diagnostic.json --out results/research_bach/variance_reproduction_v1/diagnostic --v3 diagnostic
"$BACH_GPU_PYTHON" scripts/research_bach/local_auditor.py --model-dir "$BACH_MODEL_DIR" --packet results/research_bach/variance_reproduction_v1/evidence/comparison.json --out results/research_bach/variance_reproduction_v1/comparison --v3 comparison
"$BACH_GPU_PYTHON" scripts/research_bach/local_auditor.py --model-dir "$BACH_MODEL_DIR" --packet results/research_bach/variance_reproduction_v1/multi_domain/packet.json --out results/research_bach/variance_reproduction_v1/transfer --v3 transfer
.venv/bin/python scripts/research_bach/variance_results.py --root results/research_bach/variance_reproduction_v1
.venv/bin/python -m pytest tests/test_bach_variance_aware.py tests/test_bach_verification.py tests/test_research_bach.py -q
python3 scripts/research_bach/package_v3.py --validate results/research_bach/variance_aware_20261210_v1/CHATGPT_BACH_VARIANCE_AWARE_MULTI_DOMAIN_REVIEW.zip
```

The issued reviewer ZIP can be rebuilt with
`.venv/bin/python scripts/research_bach/package_v3.py --package results/research_bach/variance_aware_20261210_v1`.
The run artifacts include a no-go decision for further procedural learning
while independent semantic labels are pending.

## Gray-box observability campaign

All scripts live in `scripts/research_bach/graybox_steps/`. Each one creates a fresh campaign
directory and refuses to overwrite an existing one. Each one refuses to start, and never stops
anything, if the harness2-qwen servers (ports 8200–8203) or other GPU jobs are running.

**1. Reproduce on archived executions.** No target executions; four GPUs; about 10 minutes.

```bash
CAMPAIGN=graybox_repro_v1 bash scripts/research_bach/graybox_steps/01_reproduce_archived.sh
```

**2. Collect new replicate sets.** This is a REAL target execution and is BLOCKED until the PI
authorizes it. It needs:
- the Phase 2 `candidate_qualification` approval;
- a PI-written `results/research_bach/approvals/graybox_new_collection.json`.

It reuses the approved Phase 2 harness and fixed fin-t1 conditions (Qwen3-32B, TP = 4) and writes
`Q2_v1-rep4…`.

```bash
RUNS=2 RUN_REAL=YES bash scripts/research_bach/graybox_steps/02_collect_new_replicates.sh
```

**3. Analyze with the new replicates.** This creates a new campaign that registers them as
TEST_EXEC.

```bash
EXTRA=4,5 CAMPAIGN=graybox_newreps_v1 bash scripts/research_bach/graybox_steps/03_analyze_with_new_replicates.sh
```

**Running steps individually:**
`.venv/bin/python -m multi_agent.research_bach.graybox {export|access|stat|llm|a4|sim|analyze|figures|synthesize|package|validate}`.
Set `BACH_GRAYBOX_CAMPAIGN` to a fresh id and `BACH_TMP_ROOT` to a short directory, because vLLM
IPC paths must stay under 107 characters.

**Standalone archive check:**
`python3 scripts/research_bach/validate_graybox_archive.py <zip>`.


---

## Update 2026-12-11 — cross-task campaign `crosstask_20261211_v1` (u4)

Cross-task campaign step scripts: scripts/research_bach/crosstask_steps/01_cpu_recovery_and_math.sh, 02_gpu_measurement.sh (GPUS=any subset, MODEL30=1 optional), 03_gpu_learning.sh (GPUS, RESET_GPU), 04_evaluate_and_package.sh. Set BACH_CROSSTASK_CAMPAIGN to a new id to reproduce without touching crosstask_20261211_v1. None of these scripts launch target executions.
