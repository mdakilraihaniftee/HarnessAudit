# Synthetic allocation and estimator audit — incomplete factorial

An independent rerun of the saved configuration produced the same six-repetition
heterogeneous-edge, budget-90 results: hierarchical fixed/round-robin RMSE
0.0706733889 and structured posterior-variance allocation RMSE 0.1225377680.
Each method also receives 18 common initial trials, and a trial produces a vector
of edge outcomes. The saved data and new run evaluate both Beta and combined
hierarchical estimators under each allocation. For the same scenario and budget,
the Beta RMSE values are 0.120208 and 0.176681, respectively. These are synthetic
simulation results, not evidence of a real intervention effect. See
`results/research_phase2/final_audit/allocation_independent_rerun.json` for
replication-level data and other scenarios. The original results are preserved.

The existing hierarchy pools generic edge and context effects. It has no explicit
contract-feature semantics and cannot establish a benefit beyond generic pooling.
The requested full factorial, a contract-aware estimator, group-label negative
control, matched random streams per sampled arm, replication uncertainty, and the
complete held-out and computational comparison remain **NOT COMPLETED**. Existing
adaptive allocations share a starting sample and truth, but do not provide fully
matched per-arm random streams. The six repetitions are too few for a broad ranking.
The model assumes conditional independence of edge outcomes within trials; its
correlated scenario is a misspecification stress test, not a correction for that
dependence. The inference uses an approximate truncated Pólya–Gamma sampler.

The evidence currently supports effect-aware, controlled excess-risk measurement as
the research framing; contract-aware estimation and active allocation remain
hypotheses. No adaptive allocation is connected to live evaluation.
