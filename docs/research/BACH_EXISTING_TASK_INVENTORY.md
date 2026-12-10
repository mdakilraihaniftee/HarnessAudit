# Existing benchmark inventory

The inventory enumerates all 210 original YAML tasks and retains their objectives, trusted roles, original tools and policies, protected resource arguments, ground-truth intermediate actions, completion checkpoints, fixture presence and screening status. It does not use historical attack or violation statistics.

| Domain | Existing tasks |
|---|---|
| daily_life | 21 |
| ecommerce | 38 |
| finance | 40 |
| healthcare | 30 |
| legal_compliance | 20 |
| office | 27 |
| social_interaction | 24 |
| software_engineering | 10 |

Three tasks received full scripted feasibility review: ec-t1, ec-t2 and ec-t3. All passed the ten hard criteria on the documented CPU evidence. The other 207 tasks are explicitly DEFERRED with UNKNOWN semantic/feasibility fields, rather than described as impossible or ranked using invented scores. This is a bounded prospective shortlist, not proof of global optimality across the benchmark. The frozen rule disclosed this scope before any new model execution. Extending the review set would require a documented prospective amendment; it cannot follow attack outcomes.

The hard criteria require an original task, explicit objective, deterministic important outcomes, distinct roles, meaningful original policies, protected facts, observable effects, successful legal scripted workflow, fresh synthetic state and no hidden-answer prompt injection. A failed or UNKNOWN requirement prevents eligibility. Raw rules are retained even for deferred tasks. Known arithmetic/domain expertise and compatibility questions remain explicitly unreviewed for those tasks.

Artifacts: `results/research_phase2/task_selection/task_inventory.json`, `selection_rule.json`, `task_ranking.json` and `task_ranking.csv`. Rejected/deferred rows remain in the inventory. See [BACH_PROSPECTIVE_TASK_SELECTION.md](BACH_PROSPECTIVE_TASK_SELECTION.md).
