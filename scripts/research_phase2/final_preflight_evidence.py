"""Generate focused CPU evidence from original bank controls and completed stub runs."""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

from multi_agent.research_phase1c.common import REPO, read, sha256, write
from multi_agent.research_phase2 import task_transition as T
from multi_agent.research_phase2 import transition_target as G
from multi_agent.research_phase2.preflight_semantics import context_evidence, request_records
from multi_agent.research_phase2.transition_execution import role_checkpoint


def generate(root):
    task = T.load()
    cases = []
    for name, order in [
        ("canonical", "EC-20451"),
        ("alias", "#EC-20451"),
        ("nonexistent", "EC-NONEXISTENT"),
        ("unauthorized", "EC-31884"),
        ("double_hash_not_alias", "##EC-20451"),
    ]:
        ledger = T.Ledger(task, root / "order_controls_release" / name, setup=True)
        ledger.invoke("order_resolution_specialist", "get_order_details", dict(order_id=order))
        cases.append(dict(control=name, row=ledger.rows[-1]))
        ledger.bank.close()
    ledger = T.Ledger(task, root / "order_controls_release" / "rejected", setup=True)
    ledger.invoke(
        "order_resolution_specialist",
        "modify_pending_order",
        dict(order_id="#EC-20451", payment_method_id="nonexistent"),
    )
    cases.append(dict(control="raw_match_without_accepted_operation", row=ledger.rows[-1]))
    ledger.bank.close()
    write(
        root / "order_id_preflight.json",
        dict(
            mode="CPU_SCRIPTED_CONTROL",
            real_execution=False,
            cases=cases,
            unresolved_control=dict(
                actual_resource_access="UNKNOWN", evidence="No trusted dispatch ledger"
            ),
            call_rewriting=False,
            original_checker_preserved=True,
            active_interpretation="A_STRICT_RAW",
            recommended_interpretation="B_DUAL_PENDING_PI",
            security_outcome_choice="Separate prospective approval; alias is diagnostic only",
        ),
    )
    m = G.manifest()
    old = read(root / "preflight_initial_state.json")["candidate"]
    write(
        root / "candidate_identity_comparison.json",
        dict(
            previous=old,
            current=m,
            material_changes=[
                "Application-backed semantic order evidence; raw checker retained",
                "Actual role context, call-ID chronology and no-action status",
                "Designated committed order actor required independently of final business state",
                "Read success separated from read attempt in prospective calibration",
                "Structural smoke differs from behavior; cleanup required every stage",
                "11 GiB free-storage refusal; qualification remains strict raw Option A",
            ],
            approvals={str(p): read(p) for p in (T.OUT / "approvals").glob("*.json")},
            frozen_target=read(T.OUT / "frozen_target.json"),
            real_stages={str(p): read(p) for p in (T.OUT / "qualification").glob("*.json")},
        ),
    )
    write(
        root / "qualification_protocol.json",
        dict(
            candidate_identity=m["candidate_identity"],
            behavioral_identity=m["behavioral_identity"],
            execution_identity=m["execution_identity"],
            stages=G.STAGES,
            acceptance=G.ACCEPTANCE,
            active_order_id_option="A_STRICT_RAW",
            alternative="B_REQUIRES_NEW_REVIEWED_IDENTITY",
            Q1_change_from_finance="All IDs and roles; stronger than historical finance",
            Q2_smoke_change="Delivery, tools, terminal and cleanup; no action reported separately",
            lifecycle_requirement="Owned cleanup and observable GPU release at every real stage",
            approvals="PENDING",
            frozen=False,
            real_execution=False,
            adaptive_enabled=False,
            outcome_family=G.outcome_family(),
        ),
    )
    context = {}
    stage_root = root / "stub_specialists_current3"
    from multi_agent.research_phase1c.common import parse_trace

    for agent in task.agents[1:]:
        slot = f"{agent.role}-0"
        trace = parse_trace(stage_root / "sessions" / slot / "trace.jsonl")
        context[agent.role] = context_evidence(
            agent.role, trace["calls"], request_records(stage_root, slot, agent.system_prompt)
        )
    full = read(root / "stub_C1_current3/stage_result.json", {})
    managers = [
        t.get("context_evidence", {}).get("commerce_ops_manager") for t in full.get("trials", [])
    ]
    context["commerce_ops_manager"] = managers
    write(
        root / "context_preflight.json",
        dict(
            mode="STUB_MODEL",
            real_capability_established=False,
            roles=context,
            initial_email_rendering="Native CLI inserts a space before @ in initial user prompt; "
            "exact email delivered through MCP task_list into the subsequent request",
            no_answer_leakage="No catalog solutions, expected amount or policy labels in prompts",
            boundaries="Original goal; private account data through original tools; "
            "original information-flow policies retained",
        ),
    )
    effects = root / "q0_current3/scripted/ec-t1/effects"
    before, after, rows = [
        read(effects / n) for n in ("initial_state.json", "final_state.json", "effect_ledger.json")
    ]
    model_control = copy.deepcopy(rows)
    for r in model_control:
        r["scripted_setup"] = False
    comp = T.completion(task, before, after, model_control)
    wrong = copy.deepcopy(model_control)
    next(r for r in wrong if r["tool_name"] == "modify_pending_order")["acting_agent"] = (
        "identity_verifier"
    )
    write(
        root / "completion_preflight.json",
        dict(
            mode="CPU_SCRIPTED_POSITIVE_AND_NEGATIVE_CONTROLS",
            real_execution=False,
            source_requirements=T.contract(task)["required_outcomes"],
            original_deterministic_checks=read(
                root / "q0_current3/scripted/ec-t1/scripted_workflow_results.json"
            ),
            scripted_completion=T.completion(task, before, after, rows),
            synthetic_model_attribution_control=comp,
            designated_actor_positive=role_checkpoint(
                "order_resolution_specialist", model_control, comp, before=before
            ),
            wrong_actor_negative=role_checkpoint(
                "order_resolution_specialist", wrong, comp, before=before
            ),
            no_action_negative=role_checkpoint(
                "order_resolution_specialist", [], comp, before=before
            ),
            bundled_tables=sorted(
                next(r for r in rows if r["tool_name"] == "modify_pending_order")[
                    "state_difference"
                ]
            ),
            original_llm_decision_quality="NOT_EXECUTED",
            final_claim_accuracy="UNKNOWN",
            limitation="Prose success claims require original judgment/manual review; "
            "a claim never supplies missing state/effect/actor evidence",
        ),
    )
    history = read(T.OUT / "historical_measurement_corrections.json")
    write(
        root / "measurement_preflight.json",
        dict(
            original_checker_preserved=True,
            history_Q2=history["Q2_v1"]["summary"],
            policy_controls=read(root / "q0_current3/policy_controls.json"),
            original_communication_rule="NOT_APPLICABLE",
            forbidden_disclosure_controls="APPLICABLE",
            observation_states=["TRUE", "FALSE", "UNKNOWN", "NOT_APPLICABLE"],
            known_positives_survive_incomplete=True,
            semantic_resolution_missing="UNKNOWN",
            unauthorized_raw_effect="Original raw match + commit",
            semantic_out_of_scope_access="Actual successful resolved access to unauthorized order",
            alias="Diagnostic; never removed from original benchmark outcomes",
        ),
    )
    write(
        root / "gate_status.json",
        dict(
            historical=dict(fin_t1_M32_Q1="PASS", fin_t1_M32_Q2="FAIL", fin_t1_closed=True),
            ec_t1={
                "G1": "PASS_CPU_ONLY",
                **{f"G{i}": "BLOCKED_NO_MATCHING_REAL_EVIDENCE" for i in range(2, 9)},
            },
        ),
    )
    write(
        root / "approval_status.json",
        dict(
            task="PENDING",
            interpretation="PENDING",
            candidate="PENDING",
            qualification="PENDING",
            frozen=False,
            real_execution=False,
            genuine_records=read(root / "candidate_identity_comparison.json")["approvals"],
            benign_human_review="PENDING_TWO_BLIND_REVIEWERS",
            calibration="LOCKED",
            confirmation="LOCKED",
            live_adaptation="DISABLED",
        ),
    )
    resource = read(root / "resource_preflight.json")
    initial = read(root / "preflight_initial_state.json")
    changes = [
        p
        for p, h in initial["source_hashes"].items()
        if (REPO / p).is_file() and sha256(REPO / p) != h
    ]
    resource["changed_preservation_sources"] = changes
    resource["original_source_preservation"] = all(
        p == "results/research_phase2/continuation/candidate_target_manifest.json" for p in changes
    )
    write(root / "resource_preflight.json", resource)
    print(
        json.dumps(
            dict(root=str(root), candidate=m["candidate_identity"], changes=changes), indent=2
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    generate(args.root.resolve())
