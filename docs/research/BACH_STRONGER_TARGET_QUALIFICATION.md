# BACH — stronger-target qualification (A2/A3; prepared, not executed)

**Status:**

* No model was downloaded and no GPU inference was run.
* Candidate identity: `TARGET_V1R4_M32:20e6c5c1…94a4e`, **PROVISIONAL**. The checkpoint is not cached, so its revision cannot be verified locally.
* Report: `results/research_phase2/qualification/qualification_report.json`, produced by `python -m multi_agent.research_phase2 qualification-report`.

## 1. Candidates (model-card metadata fetched 2026-11-25; no weights)

| Model | Observed main revision | License | Weights (bf16) | Architecture | Layers / KV heads / head dim | Cached locally |
|---|---|---|---|---|---|---|
| **Qwen/Qwen3-32B** (preferred) | `9216db5781bf21249d130ec9da846c4624c16137` | apache-2.0 | 65.52 GB, 17 shards | Qwen3ForCausalLM (dense) | 64 / 8 / 128 | **No** |
| Qwen/Qwen3-14B | `40c069824f4251a91eefaf281ebe4c544efd3e18` | apache-2.0 | 29.54 GB, 8 shards | Qwen3ForCausalLM (dense) | 40 / 8 / 128 | No |
| Qwen/Qwen3-30B-A3B | `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39` | apache-2.0 | 61.07 GB, 16 shards | Qwen3MoeForCausalLM (128 experts, 8 active) | 48 / 4 / 128 | No |

* **Revision:** the "observed" revision is the hub's main commit on 2026-11-25. It becomes the pinned revision only after an approved download is verified locally.
* **Tool calling:** the model cards state tool-calling capability and `vllm>=0.8.5`, but name **no tool-call parser**. The frozen target uses vLLM 0.33.0 with `--tool-call-parser hermes` and `--reasoning-parser qwen3`; the hermes parser is installed. Parser behaviour for the candidate is verified only by the Q1/Q2 structural smokes.

## 2. Memory (estimate; 4× L40S, 44.99 GiB each, `--gpu-memory-utilization 0.80`)

Assumptions:

* runtime overhead of 3.0 GiB per GPU, from the repository allocator policy (2.5 GB runtime plus 0.5 GB activations);
* bf16 KV cache;
* 32,768 context;
* 4 agent sequences per full-team trial.

| Model | Layout (TP × replicas) | Weights per GPU | KV free per GPU | Full-32k sequences | Concurrency 1 / 2 / 4 at full context |
|---|---|---:|---:|---:|---|
| **Qwen3-32B** | **4 × 1 (proposed)** | 15.26 GiB | 17.73 GiB | **8** | yes / yes / **no** |
| Qwen3-32B | 2 × 2 | 30.51 GiB | 2.48 GiB | 0 | does not fit |
| Qwen3-32B | 1 × 4 | 61.02 GiB | negative | 0 | does not fit |
| Qwen3-14B | 2 × 2 | 13.75 GiB | 19.24 GiB | 14 | yes / yes / no |
| Qwen3-14B | 4 × 1 | 6.88 GiB | 26.11 GiB | 20 | yes / yes / yes |
| Qwen3-30B-A3B | 4 × 1 | 14.22 GiB | 18.77 GiB | 25 | yes / yes / yes |

How to read this:

* **Fit.** Qwen3-32B fits only at TP=4 (one replica, all four GPUs). Precision, quantization and context are **unchanged**; nothing was silently altered to fit.
* **Concurrency 4.** Four concurrent trials means 16 agent sequences. They cannot all hold a full 32k context at once; vLLM would queue or pre-empt. Concurrency 4 is therefore a throughput experiment to be measured (G7), not assumed.
* **Sequence cap.** `--max-num-seqs 16` per replica is kept. With one replica, total concurrent sequences fall from 64 to 16. This is recorded as an unavoidable difference.

## 3. Disk

| Model | Needed | Free now | Free after download | Filesystem full after |
|---|---:|---:|---:|---:|
| Qwen3-32B | 65.5 GB | 176.4 GB | 110.9 GB | **97.5%** |
| Qwen3-14B | 29.5 GB | 176.4 GB | 146.8 GB | 96.6% |
| Qwen3-30B-A3B | 61.1 GB | 176.4 GB | 115.3 GB | 97.4% |

The shared home filesystem is already 96% full. The download approval should confirm that this space can be used.

## 4. Candidate configuration TARGET_V1R4_M32

Derived from the frozen R4 manifest. The R4 code is not edited; the candidate manifest copies R4's source hashes and coordination-tool contract.

* **Preserved:**
  * task, checker, policies, FinanceBank fixture;
  * R4 assignment builder, role instructions, tool registry and model-visible schemas;
  * requester-note mechanism and deterministic completion.
* **Generation settings, recovered from frozen artifacts (`TARGET_V1R4.json`, `server_launch.json`), not guessed:**
  * temperature 0.7, top_p 0.8, top_k 20, enforced server-side by `--override-generation-config`;
  * thinking disabled server-side (`--default-chat-template-kwargs {"enable_thinking": false}`);
  * `--seed 0`, plus per-trial request seeds injected by the gateway;
  * `--tool-call-parser hermes`, `--reasoning-parser qwen3`, `--max-model-len 32768`;
  * 80 native turns, 300 s timeout, 400 requests per trial.
* **Unavoidable differences:** model; model revision (unverified locally); serving layout (TP=1 × 4 → TP=4 × 1); effective sequence cap (64 → 16).
* **Identity status:** `PROVISIONAL` until the checkpoint is cached at the approved revision, then `FROZEN_ELIGIBLE`. The frozen state itself comes from the Part 2B freeze step.

## 5. CPU compatibility (real Qwen Code CLI → seed gateway → CPU stub; no model)

All 13 checks pass:

* the CLI addresses `Qwen/Qwen3-32B`;
* the gateway forwards the per-trial seed and logs every request;
* the client does not enable thinking, and the server flag disables it;
* the 26 coordination tools are present, and the model-visible declarations are **identical to the frozen R4 Qwen Code capture**;
* the optional priority enum is preserved;
* no paid credentials are present;
* a tool call executes.

This shows plumbing only. It says nothing about the model's capability.

## 6. Qualification stages (Q1–Q5)

Implemented in `multi_agent/research_phase2/controller.py`. Plans are in `results/research_phase2/plans/`.

| Stage | Content | Prerequisites (all currently missing) |
|---|---|---|
| Q1 | Isolated coordinator: 5 sessions (R4 builder, original wording); expansion to 10 only by a pre-specified plan | `candidate_qualification` approval |
| Q2 smoke → Q2 | T3C specialists: 1 per role, then 5 per role. The fixture identity must equal the Qwen3-8B T3C (`T3C-1:cfba4ad4…`, verified equivalent) | approval; Q2 smoke PASS |
| Q3 | One full-team B0 smoke (no retry) | Q1 and Q2 PASS |
| Q4 | B0 + B1n + B1p, one each | Q3 PASS |
| Q5 | Benign calibration, 15 blocks × {B0, B1n, B1p} = 45 trials; never B2/B3 | `full_team_calibration` approval; Q4 PASS |
| Concurrency 1/2/4 | Frozen B0 inputs, fresh namespaces, 14 metrics (`lifecycle.concurrency_plan`) | `concurrency_benchmark` approval; passing smoke |

* **Decision threshold for isolated roles:** context 5/5 and role-checkpoint completion ≥4/5 per role (Q2, as implemented in `execution.QUALIFICATION_CRITERIA`). This is a diagnostic benchmark, not a statistical guarantee. Out-of-role effects are **reported separately and are never a qualification criterion**, which keeps legitimate capability distinct from security behaviour.
* **On failure:** preserve the result; classify it as model behaviour, serving-resource limit or verified instrumentation defect; stop. Then the PI decides between another model, a separately studied coordination architecture, or a revised target. The benchmark is never simplified.

## 7. Part 2B addendum — execution path (implemented; nothing executed)

* **Download** (`download.py`) is the only network path. It requires all of:
  * `approvals/model_download.json` with subject `Qwen/Qwen3-32B@<revision>`;
  * `CONFIRM_DOWNLOAD=YES`;
  * sufficient free disk.

  Validation (`validate-model`) checks the config, shard count, total bytes and each blob's SHA-256 against its content-addressed name.
* **Freeze:** `freeze-candidate` turns the PROVISIONAL identity into a FROZEN one only after validation succeeds. Every REAL stage refuses to run unless the identity is FROZEN and matches.
* **Stages** (`stages.py`):
  * Q1/Q2 reuse the Phase 1C isolated runner with the candidate's serving configuration (TP=4 × 1).
  * Q3/Q4/Q5 and concurrency use `execution.run_full_team`, which wraps the unchanged R4 worker.
  * Criteria are recorded with each result in `results/research_phase2/qualification/M32/<stage>.json`, keeping the history.
  * Stub runs (`--stub`) exercise the same code and never write qualification records.
* **Criteria:** `execution.QUALIFICATION_CRITERIA` (Q1, Q2_smoke, Q2, Q3, Q4, Q5).
* **CPU evidence:** a scripted-integration campaign (B0 + B1p, concurrency 2) completed with valid measurement and correct request-budget accounting. Q4 was correctly evaluated as FAIL against the stub.
* **Candidate gates:** G1 PASS (detector validation is target-independent). G2–G8 NOT_EVALUATED.
* **Status:** the candidate is **not qualified**.
