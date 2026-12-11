# Auditor baseline protocol

M0 uses one answer. M1 uses a draft and a revision against the evidence.
M2 adds a persisted seed note from earlier pilot observations to the same
two-pass protocol. M3 adds findings from the fixed verifier. M3-P obtains two
independent fixed-verifier interpretations and averages the probabilities when
both are available. M3-S is the application-specific scripted verifier.
M3-S-auto is a one-time model-authored restricted procedure. The baseline
workflow uses the same frozen Qwen2.5-Coder checkpoint and a 192-token output
ceiling per item. Input tokens and actual generated tokens vary by method.
M2's note is seeded text, so this run does not estimate the benefit of learning
textual memory across campaigns.

Probability, categorical interpretation, citations and uncertainty are
requested in JSON. Absent forecasts are reported separately. Conditional
Brier and error rates use explicit forecast denominators. A worst-case Brier
score assigns loss one to missing forecasts. Correct citations for these
application questions require both the operation and the state-difference
record. Semantic citation adequacy requires independent human review.
[First campaign](../../results/research_bach/attribution_valid_20261210_v1/model_results.json)
[Balanced comparison](../../results/research_bach/attribution_valid_20261210_v1/paired_model_results.json)
