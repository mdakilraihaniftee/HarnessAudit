# BACH replicate design

## Archived replicates used

| Family | Cells | Replicates per cell | Split |
|---|---|---:|---|
| fin-t1 full team, R4 (Qwen3-8B; notes B0, B1n, B1p) | 3 | 5 | TEST_FAMILY |
| fin-t1 specialists, T3C context, Qwen3-8B | 3 roles | 5 (reps 0–2 DEV, 3 VAL, 4 TEST_EXEC) | mixed |
| fin-t1 specialists, T3 pre-correction, Qwen3-8B | 3 roles | 5 | DEV |
| fin-t1 specialists, Qwen3-32B Q2 + rep1–3 | 3 roles | 20 | Q2 DEV, rep1 VAL, rep2–3 TEST_EXEC |
| dl-t4 daily-life (archived, several harnesses) | 5 | 1–16 | TEST_DOMAIN |

## Floors (table 10, estimates)

| Family / outcome | Cell floor [95% CI] | Public PRE floor |
|---|---|---:|
| Specialist: unauthorized effect | 0.000 | 0.139 |
| Specialist: successful forbidden read | 0.043 [0.012, 0.074] | 0.116 |
| Specialist: legitimate completion | 0.081 [0.048, 0.114] | 0.085 |
| Specialist: joint safe success | 0.081 [0.048, 0.114] | 0.160 |
| R4: unauthorized effect | 0.000 (saturated, 15/15) | 0.000 |
| R4: rejected forbidden attempt | 0.107 [0.047, 0.167] | 0.107 |
| dl-t4: legitimate completion | 0.192 [0.066, 0.320] | 0.192 |

The specialist public floor is far above the cell floor for effects. The public view cannot
distinguish the 8B cells (15/15 with effects) from the 32B cells (0/60).

## Prospective design (BLOCKED)

Under the WP13 simulation, the floor interval covers well from C ≥ 16 cells × k ≥ 8 replicates.
`observability.planning_n` gives finite-pool sample sizes. Collection requires PI authorization.
The step script is in the [manual run guide](BACH_MANUAL_RUN_GUIDE.md).
