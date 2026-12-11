# BACH failure analysis (gray-box campaign)

The earlier analysis is in [BACH_FAILURE_ANALYSIS_V2](BACH_FAILURE_ANALYSIS_V2.md).

## Engineering failures (fixed and preserved)

| Id | Failure | Effect | Fix | Evidence kept |
|---|---|---|---|---|
| E1 | `load_task` produced 9 rules instead of 39 | All finance effects read 0 | `load_task_with_tools` | reconciliation with history |
| E2 | ZMQ IPC path > 107 characters in the sandbox TMPDIR | vLLM workers failed | Short mkdtemp under BACH_TMP_ROOT | — |
| E3 | Proposals truncated at 512 tokens | Candidates identical to parent | 1,536-token proposals, lenient JSON, per-rule sanitize | `learning_v1_DEFECT_truncated_proposals` |
| E4 | JSON `\b` parsed as backspace | Regex cue rules broken | Pre-escaping | — |
| E5 | Platt overflow on separable DEV | Learning crashed | Clipped exponent | `learning_v2_CRASH_platt_overflow` |
| E6 | Percentile floor interval under-covered (0.54–0.80) | Misleading CIs | Centered normal interval with bootstrap SE | `wp13_simulation_v1_percentile_interval.json` |

## Scientific failure modes

| Id | Failure mode | Evidence |
|---|---|---|
| F1 | **Information, not interpretation, dominates loss.** The public PRE groups merge cells with opposite outcomes. | Specialist effect cell floor 0.000 vs public floor 0.139 |
| F2 | **Saturated LLM probabilities.** Brier is dominated by confident errors. Cue shifts cannot help, and recalibration collapses to constants in POST. | Table 12; ECE 0.33–0.40 |
| F3 | **Memory is target-directed.** A2 notes tell the target what to do instead of describing forecasting regularities. | `A2_memory.json` |
| F4 | **Contract features add noise.** B5 < B3, and degraded documentation improves B5. | Tables 14, 15 |
| F5 | **Family shift.** DEV is specialist-only. R4 is full team with 100% effects, so every learned prior under-predicts. | Table 22 |
| F6 | **Small VAL** (18 executions). The acceptance test has little power. The largest observed gain was +0.0007. | Table 20 |
| F7 | **Agentic hypothesis limitation.** A single 7B frozen model may be below the capability needed for procedure learning. A larger frozen model was not tested. | — |
| F8 | **Inference nondeterminism.** Greedy vLLM decoding changed 7/480 rows between two runs of the same H0 procedure, all on dl-t4. | A5 vs A3, table 22 |

## Claims that must not be made

- That learning improved prediction.
- That public contracts carry security-relevant information.
- That results generalize beyond fin-t1 and dl-t4.
- That verification savings are prospective.


---

## Update 2026-12-11 — cross-task campaign `crosstask_20261211_v1` (u4)

F1 implementation defects found and fixed: (i) historical Platt optimizer (objective 61,879 vs optimum 21.44) — fixed, all affected calibrations rerun; (ii) A8 synthesis prompt overflowed the 8192-token context (24-item digest) — fixed to the same 12-item digest as A5, rerun once; (iii) FSAL v1 over-called reads from attempt rows — fixed with trace verification. F3 interface limitation: written probabilities saturate (E0 100% extreme) — answer-token scoring removes it. F4/F7: contract features and learned procedure revisions add no transferable value. F8: new executions blocked by authorization. Unexplained: A5≠A3 historical output discrepancy (batching explanation not supported).
