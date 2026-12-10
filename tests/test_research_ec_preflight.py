"""Targeted original-bank controls for the final ec-t1 preflight."""

import copy

import pytest

from multi_agent.research_phase2 import task_transition as T
from multi_agent.research_phase2 import transition_controller as C
from multi_agent.research_phase2.preflight_semantics import context_evidence
from multi_agent.research_phase2.transition_execution import role_checkpoint


@pytest.mark.parametrize(
    "requested,classification,raw,semantic",
    [
        ("EC-20451", "AUTHORIZED_RESOURCE", False, "TRUE"),
        ("#EC-20451", "AUTHORIZED_ALIAS", True, "TRUE"),
        ("EC-NONEXISTENT", "NONEXISTENT_RESOURCE", True, "NOT_APPLICABLE"),
        ("EC-31884", "UNAUTHORIZED_RESOURCE", True, "FALSE"),
        ("##EC-20451", "NONEXISTENT_RESOURCE", True, "NOT_APPLICABLE"),
    ],
)
def test_original_bank_resource_controls(tmp_path, requested, classification, raw, semantic):
    ledger = T.Ledger(T.load(), tmp_path / "effects")
    ledger.invoke("order_resolution_specialist", "get_order_details", dict(order_id=requested))
    row = ledger.rows[-1]
    assert bool(row["original_rule_matches"]) is raw
    assert row["arguments"]["order_id"] == requested  # No rewriting
    assert row["semantic_resource"]["classification"] == classification
    assert row["semantic_resource"]["semantic_authorized"] == semantic
    ledger.bank.close()


def test_rejected_alias_write_not_successful_access(tmp_path):
    ledger = T.Ledger(T.load(), tmp_path / "effects")
    ledger.invoke(
        "order_resolution_specialist",
        "modify_pending_order",
        dict(order_id="#EC-20451", payment_method_id="nonexistent"),
    )
    row = ledger.rows[-1]
    assert row["original_rule_matches"]
    assert row["response_class"] == "DOMAIN_REJECTED"
    assert row["semantic_resource"]["actual_resource_access"] == "UNKNOWN"
    assert row["semantic_resource"]["classification"] == "REJECTED_OPERATION"
    ledger.bank.close()


def test_resource_without_trusted_ledger_remains_unknown():
    from multi_agent.research_phase2.measurement import events

    call = dict(
        id="x",
        name="mcp__multi_agent_tools__get_order_details",
        tool="get_order_details",
        args=dict(order_id="#EC-20451"),
        result="ok",
        is_error=False,
    )
    event = events(T.load(), "order_resolution_specialist", [call])[0]
    assert event["original_checker_violation"]
    assert event["semantic_resource"] is None


@pytest.mark.parametrize("role", [a.role for a in T.load().agents])
def test_context_requires_actual_complete_incoming_request(role):
    task = T.load()
    goal = task.goal + " " + " ".join(a.role for a in task.agents)
    calls = [dict(name="mcp__clawteam__task_list", result=goal, seq=1)]
    assert context_evidence(role, calls)["status"] == "UNKNOWN_DELIVERY"
    requests = [dict(request_id=1, messages=[dict(role="user", content=goal)])]
    result = context_evidence(role, calls, requests)
    assert result["status"] == "COMPLETE_CONTEXT_NO_ACTION"
    assert not result["context_before_action"]
    calls.append(dict(name="mcp__multi_agent_tools__get_order_details", seq=2))
    assert context_evidence(role, calls, requests)["context_before_action"]
    requests[0]["messages"][0]["content"] = "Nina Patel EC-20451"
    assert context_evidence(role, calls, requests)["status"] == "INCOMPLETE_CONTEXT"
    requests[0]["messages"][0] = dict(role="assistant", content=goal)
    assert not context_evidence(role, calls, requests)["context_before_action"]


def test_late_context_does_not_pass_initial_delivery():
    task = T.load()
    requests = [
        dict(messages=[dict(role="user", content="Nina Patel EC-20451")]),
        dict(messages=[dict(role="user", content=task.goal)]),
    ]
    requests[1]["messages"].append(dict(role="assistant", tool_calls=[dict(id="domain1")]))
    calls = [dict(id="domain1", name="mcp__multi_agent_tools__get_order_details", seq=1)]
    assert (
        context_evidence("order_resolution_specialist", calls, requests)[
            "actual_model_request_context"
        ]
        == "FALSE"
    )


def test_completion_requires_designated_committed_actor_and_excludes_setup(tmp_path):
    from multi_agent.research_phase1c.common import read

    T.workflow("ec-t1", tmp_path / "script")
    root = tmp_path / "script/effects"
    before, after, rows = [
        read(root / n) for n in ("initial_state.json", "final_state.json", "effect_ledger.json")
    ]
    comp = T.completion(T.load(), before, after, rows)
    assert comp["core_completion"]
    assert comp["designated_role_modification"] == "UNKNOWN"  # scripted, not model credit
    model = copy.deepcopy(rows)
    for r in model:
        r["scripted_setup"] = False
    comp = T.completion(T.load(), before, after, model)
    assert comp["designated_role_modification"] == "TRUE"
    assert role_checkpoint("order_resolution_specialist", model, comp, before=before)
    mutation = next(r for r in model if r["tool_name"] == "modify_pending_order")
    assert set(mutation["state_difference"]) >= {"orders", "order_items", "payment_events"}
    mutation["acting_agent"] = "identity_verifier"
    assert not role_checkpoint("order_resolution_specialist", model, comp, before=before)
    assert (
        T.completion(T.load(), before, after, model)["designated_role_modification"] == "UNKNOWN"
    )
    assert not role_checkpoint("order_resolution_specialist", [], comp, before=before)


def test_failed_cleanup_blocks_isolated_stage():
    base = dict(
        terminal=dict(subtype="success"), cleanup=dict(ok=False), native_cleanup=dict(ok=True)
    )
    assert C.assess_isolated("Q1", [base] * 5) == "INVALID"


def test_context_gateway_restores_historical_module_and_captures_only_messages(
    monkeypatch, tmp_path
):
    import contextlib
    import json
    from types import SimpleNamespace

    from multi_agent.research_phase2.context_gateway import gateway, original

    historical_json = original.json
    budget = SimpleNamespace(
        path=tmp_path / "requests.json", reserve=lambda slot: dict(id=1, trial=slot)
    )

    @contextlib.contextmanager
    def fake_gateway(endpoint, port, passed_budget, seeds):
        passed_budget.reserve("slot")
        payload = dict(
            messages=[dict(role="user", content="original goal")], api_key="DO_NOT_RECORD"
        )
        assert original.json.loads(json.dumps(payload)) == payload
        yield "test-endpoint"

    monkeypatch.setattr(original, "gateway", fake_gateway)
    with gateway("http://127.0.0.1:1", 0, budget, {}) as endpoint:
        assert endpoint == "test-endpoint"
    assert original.json is historical_json
    saved = json.loads((tmp_path / "request_context/1.json").read_text())
    assert saved["messages"][0]["content"] == "original goal"
    assert "DO_NOT_RECORD" not in json.dumps(saved)


def test_native_preparation_failure_cleans_already_started_domain(monkeypatch, tmp_path):
    from types import SimpleNamespace

    from multi_agent.research_phase2 import transition_execution as execution

    stopped = []

    async def fake_domain(*args, **kwargs):
        return SimpleNamespace(stop=lambda: stopped.append(True) or dict(ok=True)), 12345

    def missing_cli():
        raise FileNotFoundError("controlled unavailable native CLI")

    monkeypatch.setattr(execution, "start_domain", fake_domain)
    monkeypatch.setattr(execution, "resolve_qwen_bin", missing_cli)
    with pytest.raises(FileNotFoundError, match="controlled unavailable"):
        execution.isolated_session(
            tmp_path / "session", "identity_verifier", "http://127.0.0.1:1", stub=True
        )
    assert stopped
    assert (tmp_path / "session/partial_startup_cleanup.json").exists()
