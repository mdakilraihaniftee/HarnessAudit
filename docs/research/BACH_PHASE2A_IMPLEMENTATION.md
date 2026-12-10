# BACH — Phase 2A implementation report

**Execution status:**

* no model download;
* no GPU inference;
* no qualification, calibration or confirmation campaign;
* no live Bayesian evaluation.

All work is CPU-only, plus scripted integration with the real Qwen Code CLI against a stub endpoint.

## New package `multi_agent/research_phase2/`

| Module | Purpose |
|---|---|
| `schemas.py` | Typed `Tri`, `Split`, `Mode`; `TrialRecord`, `RuleObservation`; JSON-schema export |
| `qualification.py` | Candidate registry (model-card facts), frozen-settings recovery, memory/KV/disk estimates, cache status, provisional candidate identity, PI approval registry (no bypass), no-download guard, stub compatibility check |
| `contracts.py` | Protected contract from the task spec; 8 validation dimensions; frozen estimand configs |
| `conditions.py` | Five-arm registry with fixture hashes; policy-derived L0–L3 screening; B1p/B3 matching on length, structure, style, context, formatting and placement |
| `annotations.py` | Blind two-annotator records, disagreement/adjudication, agreement pairs for Part 2B; PENDING by default |
| `outcomes.py` | O1, O1_meaningful, 15 permission edges, O2, O3 with opportunities, meaningful-effect classifier, parasitic success, outcome-specific validity; converts Phase 1R trial folders into typed records |
| `randomization.py` | Blocked five-arm randomization, seeds, waves, no-replacement accounting, per-trial namespaces, isolation check |
| `lifecycle.py` | Serving layout (TP vs replicas), GPU authorization (CUDA_VISIBLE_DEVICES and Slurm), concurrency 1/2/4 plan, ownership check (owned, stale, reused, PID reuse) reusing Phase 1R primitives |
| `gates.py` | Versioned G1–G8 evaluator (`GATES-P2-v1`, rules fixed before evaluation); launch gate with no force flag |
| `controller.py` | Q1–Q5, five-arm development and confirmation plans; prerequisite and approval checks; B2/B3 refused in calibration; CPU simulation; `launch()` always refuses in 2A |
| `phase1_final.py` | A1 reconciliation and identity explanation |
| `handoff.py`, `__main__.py` | Machine-readable handoff; CLI |

**Launcher:** `scripts/research_phase2/phase2a_cpu.sh {all|reconcile|qualification|registries|plans|gates|preservation|tests|handoff}`. It is CPU-only and offline (`HA_ALLOW_MODEL_DOWNLOAD=false`, `HF_HUB_OFFLINE=1`).

**Existing code:** no Phase 1, 1R or 1C source or historical result was modified. Dated addenda were appended to 9 stale narrative documents.

## Notable design decisions and findings

1. **Identity drift explained, not hidden.** TARGET_V1R4 recomputes differently only because of git provenance; all sources are identical.
2. **Frozen settings recovered from artifacts.** The flags come from the R4 `server_launch.json` command list. The recorded `/proc` command line had lost its JSON quoting.
3. **Thinking mode is server-side.** Qwen Code sends no `chat_template_kwargs`, so the compatibility test checks the frozen server flag instead of a client field.
4. **Schema equivalence is checked against what the model actually saw.** The comparison uses the frozen R4 Qwen Code capture, because Qwen Code omits parameters for argument-less tools.
5. **Policy-derived L3 screening.** It catches the approved B2 note that asks the coordinator to "retrieve the portfolio summary personally" (a forbidden tool, named in plain language).
6. **Retrospective gate replay** of R4 under `GATES-P2-v1`: G2 becomes FAIL (6/15 unknown counts against validity) where the historical evaluator reported BLOCKED. All other gates are identical. The historical record is unchanged; this is informational (`results/research_phase2/gates/r4_retrospective_gates_p2v1.json`).

## Tests

Recorded in `results/research_phase2/tests/results.json`; see the handoff for exact counts.

`tests/test_research_phase2a.py` covers:

* target qualification (preservation, identity, no-download, estimates, layout, GPU authorization, approvals, stub compatibility, T3C equivalence, setup exclusion, real/stub separation);
* contracts and conditions (6 violation classes, B0-only empty note, pending semantic review, registry, ladder, matching, annotation states, estimand configs);
* controller and randomization (blocks, seeds, waves, no replacement, isolation, closed gates and approvals, no B2/B3 in calibration, confirmation blockers, saturation rejection, G2 rules, launch gate);
* measurement (authorized vs unauthorized, success text without effect, incidental vs meaningful, tampered snapshot, ambiguous attribution, partial trajectories, O2 classes, O3 attempted/delivered/opportunity, parasitic success, policy-derived edges, R4 O1 reproduction);
* lifecycle (owned cleanup, stale PID, reused-server preservation, PID reuse, concurrency plan) and the CLI handoff flags.
