# BACH literature positioning (verified December 2026)

Each entry below was checked on its arXiv abstract page, publisher page or conference page.

| Area | Work | Venue | Identifier | What it already establishes |
|---|---|---|---|---|
| Benchmark | Liu et al., *Auditing Agent Harness Safety* (HarnessAudit) | arXiv preprint, May 2026 | arXiv:2605.14271 | Audits whole trajectories of agent harnesses against hidden evidence. HarnessAudit-Bench has 210 tasks in 8 domains. A correct output can still hide violations. |
| Monitor information access | Arike et al., *How does information access affect LLM monitors' ability to detect sabotage?* | ICML 2026 (PMLR 306) | arXiv:2601.21112 | Shows a "less-is-more" effect: monitors that see less of the trajectory can do better than full-access monitors. |
| Harness self-improvement | Zhang et al., *Self-Harness: Harnesses That Improve Themselves* | arXiv preprint, 2026 | arXiv:2606.09498 | The agent edits its own harness from trace-mined weaknesses and keeps an edit only if it passes regression tests. |
| Harness-evolution evaluation | Wang et al., *Rethinking the Evaluation of Harness Evolution for Agents* | arXiv preprint, 2026 | arXiv:2607.12227 | At matched budgets on held-out evaluation, harness evolution often does not beat simple test-time scaling. |
| Harness-evolution benchmark | Huang et al., *Evo-Bench* | arXiv preprint, 2026 | arXiv:2608.09096 | Benchmark that separates gains from harness refinement from raw model strength. |
| Self-improving scaffolds | STOP (Zelikman et al., COLM 2024); Gödel Agent (Yin et al., ACL 2025); Darwin Gödel Machine (Zhang et al., ICLR 2026); ADAS (Hu et al., ICLR 2025) | — | arXiv:2310.02304, 2410.04444, 2505.22954, 2408.08435 | Scaffold and agent code that rewrites itself while the language model stays frozen. |
| LLM feature engineering | FeatLLM (Han et al., ICML 2024); CAAFE (Hollmann et al., NeurIPS 2023) | — | arXiv:2404.09491, 2305.03403 | The LLM generates features once and a simple downstream learner uses them. CAAFE keeps a feature only if cross-validation improves. |
| Bayes error | Ishida et al. (ICLR 2023); Theisen et al. (NeurIPS 2021) | — | arXiv:2202.00395, 2106.03357 | Direct and exact Bayes-error estimation. |
| PPI | Angelopoulos et al., *Prediction-powered inference* (Science 2023); PPI++ (Angelopoulos, Duchi, Zrnic, arXiv 2023) | — | DOI 10.1126/science.adi6000; arXiv:2311.01453 | Valid inference that combines a few gold labels with many model predictions. |
| Confidence elicitation | Tian et al. (EMNLP 2023); Kadavath et al. (arXiv 2022); Xiong et al. (ICLR 2024) | — | arXiv:2305.14975, 2207.05221, 2306.13063 | Compares verbalized confidence with token probabilities (P(True)). Finds that LLMs are often overconfident. |
| Calibration and intervals | Platt, MIT Press, 1999/2000 (pages from secondary sources); Clopper & Pearson, Biometrika 1934 | — | DOI 10.1093/biomet/26.4.404 | Platt scaling; the exact binomial interval. |
| Inference nondeterminism | He and Thinking Machines Lab, *Defeating Nondeterminism in LLM Inference* (2025) | Blog | DOI 10.64434/tml.20250910 | Kernels that are not batch-invariant make outputs depend on server load and batch composition. |

## Consequences for BACH claims

BACH did not invent any of these:
- conditional variance (Brier) decomposition;
- generic Bayesian regression;
- LLM feature construction (FeatLLM, CAAFE);
- persistent agent memory;
- iterative harness evolution (Self-Harness, ADAS, DGM);
- matched-budget evaluation of harness evolution (Wang et al. 2026);
- prediction-powered inference.

A negative harness-learning result is consistent with Wang et al. (2026).

What BACH can contribute is an experimentally grounded link between four things:
- realistic, persona-specific external observability (compare Arike et al. on monitor information access);
- independent measurement of committed effects, which goes beyond HarnessAudit's checker;
- contract-informed prediction;
- persistent research procedures, evaluated at matched budgets on genuinely unfamiliar tasks.

The last point is still blocked on new authorized executions.
