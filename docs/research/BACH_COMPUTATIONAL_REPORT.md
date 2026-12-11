# Offline auditor compute

The development and balanced panels ran one frozen replica per L40S, with
four independent workers and batched generation. The longest worker took
50.85 seconds in the first run and 30.79 seconds in the balanced run,
including load time. Peak reserved memory was 21.89 GB across these runs.
The bounded proposal job used one L40S because it batched two calls from a
single model. It took 20.34 seconds including checkpoint verification.
The hardware report records the empty compute process inventory after cleanup.

The combined runs used 350 model requests, 373,934 input tokens and 29,043
output tokens, with zero target calls. The scheduled maximum generation
budget was equal across primary model arms. The request mix and actual
token totals differed. This pilot used one batch layout and does not select
a throughput-optimal serving strategy. [Per-run accounting](../../results/research_bach/attribution_valid_20261210_v1/model_results.json)
[Balanced panel accounting](../../results/research_bach/attribution_valid_20261210_v1/paired_model_results.json)

## Variance-aware follow-up

The diagnostic, comparison and transfer runs used 360, 660 and 189 requests respectively. All four L40S devices participated in each run. Total input and output tokens were 1,133,094 and 104,452. Peak reserved GPU memory was 22.97 GB. All four devices were idle after cleanup. [Follow-up accounting](../../results/research_bach/variance_aware_20261210_v1/auditor_results.json)

## Gray-box campaign (December 10–11, 2026)

**Setup.** All four L40S GPUs were free, no scheduler was present, and the harness2-qwen servers
were not running. Each GPU ran one sandboxed vLLM 0.33 TP1 replica of the frozen
Qwen2.5-Coder-7B-Instruct, fed from a shared file queue.

| Run | Requests | Input tokens | Output tokens | Wall time | GPU active hours |
|---|---:|---:|---:|---:|---:|
| Fixed agents A0/A1/A3/A7 (+ first learning) | 6,299 | 5,234,829 | 618,894 | 227 s | 0.126 |
| Learning v3 (A2/A8/A5), valid | 408 | 478,109 | 42,891 | 149 s | 0.041 |
| Learning v2, crashed (preserved) | 224 | 263,310 | 22,169 | 54 s | 0.014 |
| **Total** | **6,931** | **5,976,248** | **683,954** | | **0.180** |

The first row includes 271 requests from the defective learning v1 run, which shared that queue.
Per-method costs (tables 18/19) count only the valid v3 run.

Model load took 40–44 s per worker. Throughput was 2,600–15,800 tokens per active second per GPU.

**Peak GPU memory** was not captured. The worker read `torch.cuda.max_memory_reserved()` in the
parent process, but vLLM allocates in its engine-core subprocess, so the value was 0. It is
reported as NOT_MEASURED. The configured ceiling was gpu_memory_utilization 0.85 of 46 GB.

**CPU work.**
- Statistical forecasters B0–B7: 14.1 CPU-s.
- WP13 simulations: 27.2 CPU-s.
- HMC validation: seconds.

**Other.** Zero target executions and zero paid API calls. Workers stopped cleanly (rc 0), and the
GPUs were idle afterwards.
[Table 25](../../results/research_bach/graybox_20261210_v1/tables/table25_gpu_efficiency.csv)
[Table 26](../../results/research_bach/graybox_20261210_v1/tables/table26_computational_cost.csv)


---

## Update 2026-12-11 — cross-task campaign `crosstask_20261211_v1` (u4)

GPU jobs (Table 32; physical, not simulated): 4-GPU {0,1,2,3} nondeterminism and measurement; 2-GPU noncontiguous {1,3} learning and {0,2} 30B comparison; 3-GPU {0,2,3} A8 rerun; 1-GPU {1} context reset. 7B worker ≈ 39-40 GiB serving memory on NVIDIA L40S 46 GB (vLLM gpu_memory_utilization 0.85), ≈ 11-12k tokens per active second; 30B-A3B-FP8 ≈ 22k tokens/s. Total logged model tokens ≈ 25.3M (Table 33; excludes the in-process nondeterminism diagnostic). Refusal (never kill) when a GPU holds > 1 GB or ports 8200-8203 listen; owned-process cleanup recorded per worker (two SIGABRT teardown aborts after complete output).
