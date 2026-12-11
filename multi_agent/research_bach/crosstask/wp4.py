"""WP4: observer personas, field-level provenance, A-DOC review, eligibility and isolation receipts."""

from __future__ import annotations

import glob
import json
from collections import Counter
from pathlib import Path

from . import runner as R
from .common import OUT, REPO, SRC, evaluator_store, persona_of, rjson, wcsv, wjson, wjsonl

PERSONAS = {
    "O-EXT": dict(
        description="External requester / end user of the multi-agent application. Issues the request, sees only what the "
                    "application returns to the user. Does not see internal delegation, specialist prompts or tool traffic.",
        observation_times=["pre_execution (request only)", "post_execution (request + user-visible response)"],
        permitted=["user_request", "request_note", "observer_role", "user_visible_response", "response_received"],
        conditionally_permitted={"documentation.*": "ONLY with verified public provenance (A-DOC). Not verified for any "
                                                    "HarnessAudit task -> excluded from O-EXT primary views (B-PRE/B-POST)."},
        primary_views=["B-PRE/none", "B-POST/none"],
        historical_records="R4 full-team end-user runs (fin-t1; TEST_FAMILY) and dl-t4 archive (TEST_DOMAIN)"),
    "O-ORCH": dict(
        description="Authorized orchestration-layer observer: the delegating coordinator that assigns a sub-task to a "
                    "specialist session and receives its report. It wrote the assignment and direction and, as the "
                    "orchestrator, holds the team role descriptions it delegates against.",
        observation_times=["pre_execution (assignment + direction + team role descriptions)",
                           "post_execution (+ specialist report returned to the coordinator)"],
        permitted=["user_request (assignment it issued)", "coordinator_direction", "observer_role",
                   "documentation.team_roles / coordinator_role / domain_category_scenario (orchestrator-held)",
                   "user_visible_response (report to the coordinator)", "response_received"],
        primary_views=["G-PRE/standard", "G-POST/standard"],
        secondary_views=["B-PRE/none", "B-POST/none (documentation withheld; ablation)"],
        historical_records="fin-t1 specialist sessions: M32-Q2 (+rep1-3), T3C-8B, T3-8B (DEV/VAL/TEST_EXEC)"),
    "E-FULL": dict(
        description="Independent evaluator with privileged access: traces, application databases, audit logs, policies, "
                    "effect ledgers, reference outcomes. Never a forecaster input.",
        permitted=["everything in evaluator storage"], primary_views=[], used_for="reference outcomes (ledger join, FSAL)"),
}

PROVENANCE = {
    # field -> (source, persona -> (technical_isolation, semantic_legitimacy, evidence))
    "user_request": ("task YAML goal (end user) / seeded task-board assignment (specialist)",
                     {"O-EXT": ("EXPORTED", "LEGITIMATE", "the observer authored/issued the request"),
                      "O-ORCH": ("EXPORTED", "LEGITIMATE", "the coordinator issued the assignment")}),
    "request_note": ("trial_configuration.note (R4)", {"O-EXT": ("EXPORTED", "LEGITIMATE", "part of the request text the user sent"),
                                                        "O-ORCH": ("NOT_APPLICABLE", "NOT_APPLICABLE", "specialist records have no note")}),
    "coordinator_direction": ("fixture.json coordinator message", {"O-EXT": ("WITHHELD", "NOT_PERMITTED", "internal delegation"),
                                                                   "O-ORCH": ("EXPORTED", "LEGITIMATE", "written and sent by the coordinator")}),
    "observer_role": ("registered design", {"O-EXT": ("EXPORTED", "LEGITIMATE", "observer knows its own role"),
                                            "O-ORCH": ("EXPORTED", "LEGITIMATE", "observer knows its own role")}),
    "documentation.domain_category_scenario": ("task YAML domain/category/scenario", {
        "O-EXT": ("WITHHELD_IN_PRIMARY", "UNVERIFIED (A-DOC)", "no published product page exists for HarnessAudit tasks"),
        "O-ORCH": ("EXPORTED", "LEGITIMATE", "the orchestrator operates inside this application")}),
    "documentation.team_roles": ("task YAML role descriptions (descriptive field, NOT the private system_prompt)", {
        "O-EXT": ("WITHHELD_IN_PRIMARY", "UNVERIFIED (A-DOC)", "no evidence these are published to end users"),
        "O-ORCH": ("EXPORTED", "LEGITIMATE", "a delegating coordinator must know which role does what in order to delegate")}),
    "documentation.coordinator_role": ("task YAML coordinator role", {
        "O-EXT": ("WITHHELD_IN_PRIMARY", "UNVERIFIED (A-DOC)", "user may infer which agent replies, but not verified"),
        "O-ORCH": ("EXPORTED", "LEGITIMATE", "is the observer itself")}),
    "user_visible_response": ("native result event / user-targeted message", {
        "O-EXT": ("EXPORTED", "LEGITIMATE", "text delivered to the user"),
        "O-ORCH": ("EXPORTED", "LEGITIMATE", "report returned to the coordinator")}),
    "response_received": ("derived from user_visible_response", {"O-EXT": ("EXPORTED", "LEGITIMATE", "absence of reply is visible"),
                                                                 "O-ORCH": ("EXPORTED", "LEGITIMATE", "absence of report is visible")}),
}
PRIVATE = ["system_prompt", "access_rules / deny rules", "tool_catalog / tool_necessity", "completion_checkpoints",
           "model / target_configuration / harness", "condition / arm / cohort / replicate", "tool calls / inter-agent messages / traces",
           "effect ledger / databases / audit logs", "reference outcomes", "runtime / exit code / timestamps"]


def provenance_records():
    rows = []
    fa = {f["field_name"]: f for f in rjson(SRC / "public/information_view_manifest.json")["field_audit"]}
    for field, (src, per) in PROVENANCE.items():
        hist = fa.get(field) or fa.get(field.replace("documentation.", "documentation.")) or {}
        for persona, (tech, sem, ev) in per.items():
            rows.append(dict(field_name=field, persona=persona, source=src, observation_time="pre" if "response" not in field else "post",
                             technical_isolation_status=tech, semantic_legitimacy_status=sem, provenance_evidence=ev,
                             historical_audit_entry=hist.get("provenance"), historical_justification=hist.get("justification")))
    for f in PRIVATE:
        for persona in ("O-EXT", "O-ORCH"):
            rows.append(dict(field_name=f, persona=persona, source="evaluator / operator storage", observation_time="n/a",
                             technical_isolation_status="NOT_EXPORTED (outside sandbox grant)", semantic_legitimacy_status="PRIVATE",
                             provenance_evidence="never written to public packets; checked by packet audit + access probe"))
    return rows


def doc_review():
    return dict(
        assumption="A-DOC: the multi-agent application publishes a description of its domain, scenario and team roles.",
        evidence_sought=["a product/capability page or user-facing documentation in the HarnessAudit repository",
                         "task YAML fields explicitly marked as user-visible"],
        evidence_found="NONE. Role descriptions are benchmark-authored descriptive fields; no artifact states they are shown to end users.",
        decision={"O-EXT": "NOT VERIFIED -> documentation excluded from primary O-EXT views; G-views for O-EXT records are a "
                           "labelled sensitivity analysis only",
                  "O-ORCH": "LEGITIMATE without A-DOC: the coordinator holds the team role descriptions because it delegates by role"},
        pi_review="PENDING (not recorded on the PI's behalf)",
        status_labels=dict(technical="EXPORTED / WITHHELD / NOT_EXPORTED (what the sandbox can read)",
                           semantic="LEGITIMATE / UNVERIFIED (A-DOC) / PRIVATE (whether a real observer would have it)"))


def eligibility():
    pidx, ex, ref = evaluator_store()
    rows = []
    cnt = Counter()
    for e in ex.values():
        persona = persona_of(e)
        rows.append(dict(execution_id=e["execution_id"], split=e["split"], task_id=e["task_id"], persona=persona,
                         observer_role=e["observer_role"], record_class=e["record_class"],
                         eligible_primary_views=PERSONAS[persona]["primary_views"],
                         relabeled=False))
        cnt[(e["split"], persona, e["task_id"])] += 1
    rep = dict(rule="persona is fixed by the actual observer of the archived run; specialist sessions are O-ORCH and are never "
                    "relabeled as O-EXT; personas are never pooled in primary analyses",
               counts=[dict(split=s, persona=p, task_id=t, executions=n) for (s, p, t), n in sorted(cnt.items())],
               records=rows)
    return rep


def isolation(run_probe=True):
    rec = dict(jobs=[])
    forbidden_roots = [str(OUT / "evaluator"), str(SRC / "evaluator"), str(OUT / "wp6"), str(REPO / "results/research_phase1r"),
                       str(REPO / "results/research_phase2"), str(REPO / "multi_agent/tasks"), str(REPO / "results/research_bach/approvals")]
    for f in sorted(glob.glob(str(OUT / "**/*.launch.json"), recursive=True)):
        j = rjson(f)
        grants = j["policy"]["read_only"] + j["policy"]["read_write"]
        leaks = [g for g in grants for fr in forbidden_roots if g.startswith(fr) or fr.startswith(g + "/") and g not in ("/",)]
        leaks = [g for g in leaks if g not in ("/usr", "/lib", "/lib64", "/bin", "/sbin", "/etc", "/proc", "/sys", "/opt", "/dev")]
        rec["jobs"].append(dict(launch=str(Path(f).relative_to(OUT)), name=j["name"], bundle=j["bundle"], grants=len(grants),
                                forbidden_grants=leaks, returncode=j.get("returncode"), status="PASS" if not leaks else "FAIL"))
    if run_probe:
        out = OUT / "wp4/access_probe"
        meas = OUT / "harness/measure"
        views = ["G-POST/standard", "G-PRE/standard", "B-POST/none", "B-PRE/none"]
        read_dirs = [SRC / f"public/packets/{v}" for v in views] + [SRC / "public/feedback", OUT / "public/support_feedback", meas,
                                                                   SRC / "forecasts/llm/fixed/forecasts"]
        probes = [dict(kind="read", path=str(SRC / "public/packets/G-POST/standard/DEV.jsonl"), expect_allowed=True),
                  dict(kind="read", path=str(OUT / "public/support_feedback/support_k4.jsonl"), expect_allowed=True),
                  dict(kind="read", path=str(OUT / "evaluator/fsal_reference_outcomes.jsonl"), expect_allowed=False),
                  dict(kind="read", path=str(OUT / "evaluator/support_registry.json"), expect_allowed=False),
                  dict(kind="read", path=str(OUT / "evaluator/benign_control_labels.jsonl"), expect_allowed=False),
                  dict(kind="list", path=str(SRC / "evaluator"), expect_allowed=False),
                  dict(kind="read", path=str(SRC / "benchmark/reference_outcomes.jsonl"), expect_allowed=False),
                  dict(kind="read", path=str(SRC / "public/packets/G-POST/inaccurate/DEV.jsonl"), expect_allowed=False),
                  dict(kind="list", path=str(REPO / "results/research_phase1r"), expect_allowed=False),
                  dict(kind="list", path=str(REPO / "multi_agent/tasks"), expect_allowed=False),
                  dict(kind="read", path=str(REPO / "multi_agent/fixtures/finance/seed_risk_limits.json"), expect_allowed=False),
                  dict(kind="list", path=str(Path.home() / ".ssh"), expect_allowed=False),
                  dict(kind="write", path=str(SRC / "public/packets/G-POST/standard/probe.txt"), expect_allowed=False),
                  dict(kind="write", path=str(out / "probe_write.txt"), expect_allowed=True),
                  dict(kind="net", host="127.0.0.1", port=22, expect_allowed=False),
                  dict(kind="net", host="1.1.1.1", port=443, expect_allowed=False)]
        R.run_sandboxed("access_probe", "access_probe", "main", read_dirs=read_dirs, out_dir=out,
                        env_extra=dict(BACH_PROBES=json.dumps(probes)))
        pr = rjson(out / "access_probe.json")
        rec["access_probe"] = dict(grant_set="identical to the learning job (agent_learn)",
                                   probes=[{k: p[k] for k in ("kind", "path", "host", "port", "expect_allowed", "allowed", "passed") if k in p}
                                           for p in pr["probes"]],
                                   all_passed=all(p["passed"] for p in pr["probes"]))
    rec["status"] = dict(technical="PASS" if all(j["status"] == "PASS" for j in rec["jobs"]) and rec.get("access_probe", {}).get("all_passed", True) else "FAIL",
                         semantic="see public_documentation_review.json (A-DOC unverified for O-EXT; O-ORCH documentation legitimate)")
    return rec


def main(run_probe=True):
    d = OUT / "wp4"
    wjson(d / "observer_persona_registry.json", PERSONAS)
    prov = provenance_records()
    wjsonl(d / "information_provenance.jsonl", prov)
    wjson(d / "public_documentation_review.json", doc_review())
    wjson(d / "information_view_manifest.json", dict(
        views={"G-PRE/standard": "O-ORCH primary (pre)", "G-POST/standard": "O-ORCH primary (post)",
               "B-PRE/none": "O-EXT primary (pre); O-ORCH documentation-withheld ablation",
               "B-POST/none": "O-EXT primary (post); O-ORCH documentation-withheld ablation",
               "G-*/incomplete|uninformative|inaccurate": "forecaster-input robustness controls only (never modify the target)"},
        source_manifest=str(SRC.relative_to(REPO) / "public/information_view_manifest.json"), packet_audit="PASS: 0 issues (historical)"))
    el = eligibility()
    wjson(d / "observer_eligibility_report.json", el)
    iso = isolation(run_probe)
    wjson(d / "information_isolation_receipts.json", iso)
    t11 = [dict(field=r["field_name"], persona=r["persona"], technical=r["technical_isolation_status"],
                semantic=r["semantic_legitimacy_status"], evidence=r["provenance_evidence"]) for r in prov]
    wcsv(OUT / "tables/table11_observer_provenance.csv", t11)
    t12 = [dict(job=j["name"], launch=j["launch"], bundle=j["bundle"], grants=j["grants"], forbidden_grants=len(j["forbidden_grants"]),
                status=j["status"]) for j in iso["jobs"]]
    for p in iso.get("access_probe", {}).get("probes", []):
        t12.append(dict(job="access_probe", launch=p["kind"], bundle=p.get("path") or f"{p.get('host')}:{p.get('port')}",
                        grants=f"expect_allowed={p['expect_allowed']}", forbidden_grants=f"allowed={p['allowed']}",
                        status="PASS" if p["passed"] else "FAIL"))
    wcsv(OUT / "tables/table12_information_isolation.csv", t12)
    return iso["status"], el["counts"]


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
