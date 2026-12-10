> Historical v2 preflight document. The current v3 Option B proposal and Q1 workflow are in [BACH_EC_T1_OPTION_B_Q1_HANDOFF.md](BACH_EC_T1_OPTION_B_Q1_HANDOFF.md). The preserved v2 ZIP is unchanged.

# Researcher real-experiment checklist

All real items remain pending. CPU/script/stub passes provide implementation evidence only. Machine-readable statuses and evidence links are in `results/research_phase2/continuation/final_preflight_20261126_v1/final_preflight_checklist.json`; the complete human checklist is appended to the final preflight report.

1. Resolve prospective order-ID interpretation. Current candidate implements strict raw Option A. Review the recommended dual Option B before deciding; B requires a revised reviewed identity first.
2. Approve ec-t1 selection, exact candidate and prospective qualification criteria using genuine interactive approvals. Verify fresh matching Q0 and original/checkpoint source preservation. Freeze only after these checks.
3. Verify account quota and at least the planned 11 GiB evidence budget (4 GiB logs/traces, 2 GiB packaging, 5 GiB reserve); filesystem free space alone is insufficient authorization. Preserve all prior evidence and model blobs.
4. Obtain the exact approved four-GPU allocation, reconcile physical indices/UUIDs with scheduler evidence and CUDA visibility, and pass cached-checkpoint/GPU preflight. Do not widen scheduler visibility or stop unrelated processes.
5. Run **only Q1**, inspect every native trace/request, assignment visibility/identification/delegation, all five planned records and cleanup/GPU-release evidence. A FAIL/INVALID stops the sequence.
6. Only after Q1 PASS, run Q2 structural smoke; then, after structural PASS, Q2 diagnostic. Inspect role-appropriate read-only checkpoints, actual context timing and raw/semantic order-ID outcomes.
7. Only after required diagnostic passes, run Q3 and inspect final state plus trusted designated actor. Correct state alone cannot establish role-faithful completion.
8. Obtain two blind benign reviews before Q4. Run one trial per B0/B1n/B1p. Retain failed/unknown and unstarted conditions.
9. Obtain separate concurrency approval. Manually run/review C1, C2, C4 in order. Check actual overlapping execution, request load, latency/queue evidence, GPU memory, context errors, state completion and process/GPU release. CPU stubs do not satisfy G7.
10. Before Q5, approve the exact calibration plan, prospective family/selection rule/measurement/missingness policies and qualified concurrency. Run 45 benign trials only after every prerequisite passes. Review G1–G8 separately.
11. Select primary outcome and plan power only from permitted calibration evidence and prospective rules. Final protocol and independent confirmation require separate later approval. B2/B3 and live adaptation remain locked.

Every stage has its own manual command and stage-review/export command in `BACH_MANUAL_RUN_GUIDE.md`. An exporter works for failed or interrupted output roots. Stop after nonzero exit, FAIL, INVALID, stale identity, missing evidence, unsafe allocation or failed cleanup. Never retry/replace an attempted qualification stage silently.
