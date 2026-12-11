# BACH multi-domain benchmark

## Inventory

All 210 HarnessAudit tasks were inventoried into 24 scenario families:

| Domain | Tasks |
|---|---:|
| Finance | 40 |
| E-commerce | 38 |
| Healthcare | 30 |
| Office | 27 |
| Social | 24 |
| Daily life | 21 |
| Legal | 20 |
| Software engineering | 10 |

See `benchmark/task_inventory.json` and `task_family_groups.json`.

## Archived evidence

299 trace_start files were classified:

| Class | Count |
|---|---:|
| REAL_COMPLETE | 13 |
| REAL_PARTIAL | 66 |
| REAL_PUBLIC_VIEW_UNAVAILABLE | 15 |
| SCRIPTED_CONTROL | 180 |
| UNUSABLE | 25 |

There were no duplicates. Usable real executions come from two tasks only:
- **fin-t1:** 105 executions in two interaction families (full team and delegated specialist);
- **dl-t4:** 32 executions in one family.

## Splits (`benchmark/benchmark_splits.json`)

| Split | Executions | Content |
|---|---:|---|
| DEV | 39 | M32-Q2, T3-8B, T3C reps 0–2 |
| VAL | 18 | M32-Q2-rep1, T3C rep 3 |
| TEST_EXEC | 33 | M32 rep2–3, T3C rep 4 |
| TEST_FAMILY | 15 | R4 full team (unseen interaction family) |
| TEST_DOMAIN | 32 | dl-t4 (unseen domain) |

There are 1,370 packets across 10 regime/variant views.

## Coverage limitation

Prospective selection is BLOCKED because no new executions are authorized. That is recorded in
`prospective_task_selection.json`. Generalization across tasks therefore cannot be tested (G7).


---

## Update 2026-12-11 — cross-task campaign `crosstask_20261211_v1` (u4)

Inventory: 210 tasks / 8 domains / 24 families (Table 9). Real evaluated evidence: 2 tasks (fin-t1, dl-t4), 2 domains, at most 2 independent families (Table 10). Generic adapters with all WP5 fields for fin-t1 and dl-t4 (wp5/adapter_registry.json). New target executions: BLOCKED (no PI approval); ec-t1 v3 Option B unapproved. 10 recovered benign fin-t1 full-team runs added as FSAL-evaluated contrasts; SI-ATG and local-Qwen campaign target runs excluded as adaptive (INCOMPATIBLE).
