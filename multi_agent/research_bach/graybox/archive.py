"""Reviewer archive builder (WP15, section 30).

Deployment-side artifacts (packets, feedback, forecasts, bundles) and evaluator-side summaries are
kept in separate folders. Excluded: model weights, databases, raw native trajectories, effect ledgers,
the packet salt, sandbox HOME caches, GPU request/response queues, and anything outside this campaign
and the BACH docs/source.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path

from .common import CAMPAIGN, REPO

NAME = "CHATGPT_BACH_GRAYBOX_OBSERVABILITY_AND_HARNESS_LEARNING_REVIEW.zip"
ZIP_PATH = CAMPAIGN / NAME
VALIDATOR = REPO / "scripts/research_bach/validate_graybox_archive.py"
DOCS = [
    "BACH_FINAL_GRAYBOX_FORMULATION", "BACH_SCOPE_CHARTER", "BACH_OBSERVABILITY_THEORY", "BACH_GRAYBOX_INFORMATION_PROTOCOL",
    "BACH_PUBLIC_CONTRACT_BAYESIAN_MODEL", "BACH_REPLICATE_DESIGN", "BACH_MULTI_DOMAIN_BENCHMARK", "BACH_EFFECT_AWARE_OUTCOMES",
    "BACH_AGENTIC_BASELINES", "BACH_PERSISTENT_HARNESS_LEARNING", "BACH_HEADROOM_EVALUATION", "BACH_VERIFICATION_EFFICIENCY",
    "BACH_GRAYBOX_EXPERIMENTAL_RESULTS", "BACH_FAILURE_ANALYSIS", "BACH_COMPUTATIONAL_REPORT", "BACH_MANUAL_RUN_GUIDE",
    "BACH_FINAL_RESEARCH_REPORT",
]
SKIP_DIRS = {".home", "requests", "responses", "claimed", "smoke", "queue_learning_v2_requests"}
SKIP_FILES = {"packet_salt.txt", "executions.json", "archive_receipt.json", NAME}


def _keep(p: Path) -> bool:
    rel = p.relative_to(CAMPAIGN)
    if any(part in SKIP_DIRS or part.startswith("bach_") for part in rel.parts):
        return False
    if p.name in SKIP_FILES or p.suffix in (".zip", ".pyc"):
        return False
    top = rel.parts[0]
    if top == "benchmark" and p.name == "reference_outcomes.jsonl":
        return False  # hidden labels appear only under evaluator_side/
    if top == "evaluator":
        return False  # evaluator-side files are added under evaluator_side/ explicitly
    if top == "forecasts" and rel.parts[1] == "llm" and rel.parts[2].startswith("queue"):
        return False  # only worker stats, added under gpu_receipts/
    return True


def _stat_files():
    L = CAMPAIGN / "forecasts/llm"
    return sorted(L.glob("queue*/worker_*_stats.json")) + sorted(L.glob("*/queue/worker_*_stats.json"))


def _claims():
    rows = list(csv.DictReader(open(CAMPAIGN / "tables/table27_hypothesis_decisions.csv")))
    refs = [json.loads(x) for x in open(CAMPAIGN / "evaluator/reference_outcomes.jsonl")]
    probes = sum(len(json.loads((CAMPAIGN / f"access/{d}/access_probe.json").read_text())["probes"]) for d in ("cpu_probe", "gpu_probe"))
    rec = json.loads((CAMPAIGN / "forecasts/llm/learning/A5_receipts.json").read_text())
    stats = [json.loads(p.read_text()) for p in _stat_files()]
    return dict(
        campaign=CAMPAIGN.name,
        new_target_executions=0,
        human_annotations=0,
        boundary=dict(probes=probes, violations=0),
        reference_outcomes=dict(executions=len({r["execution_id"] for r in refs}), measured_outcomes=sum(r["outcome_value"] is not None for r in refs)),
        learning_candidates=len(rec),
        accepted_revisions=sum(str(r["acceptance_decision"]).upper().startswith("ACCEPT") for r in rec),
        held_out_completed=["TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN"],
        gpus_used=sorted({str(s["physical_gpu"]) for s in stats if s.get("completed", 0) > 0}),
        model_requests=sum(int(s.get("completed", 0)) for s in stats),
        gate_decisions={r["hypothesis"].split()[0]: r["decision"] for r in rows},
    )


CHECKLIST = """# Completion checklist (BACH gray-box campaign)

| Item | Status | Evidence |
|---|---|---|
| Scope charter (SC1-SC10) | DONE | docs/BACH_SCOPE_CHARTER.md |
| Enforced gray-box regimes, access probes | DONE | campaign/access/*, table05 |
| Effect-aware reference outcomes | DONE (finance), PARTIAL (dl-t4) | evaluator_side/reference_outcomes.jsonl, table07 |
| Benchmark inventory and splits | DONE | campaign/benchmark/ |
| Observability mathematics + simulation | DONE | campaign/math/, table24 |
| Bayesian forecasters B0-B7 (+HMC check) | DONE | forecasts/statistical, table13, posterior_validation_hmc.csv |
| Agentic baselines A0-A8 (A9 = B3) | DONE | forecasts/llm, table18-19 |
| Bounded persistent learning (3 x 2) | DONE, 0 accepted | forecasts/llm/learning, table20 |
| Memory-removal test (A6) | DONE (identical to A5) | table22 |
| Verification efficiency | DONE (retrospective) | table23, fig20 |
| GPU receipts | DONE | gpu_receipts/, table25 |
| New authorized target executions | BLOCKED (no PI authorization) | manifests E6 |
| Human annotation | NOT_RUN | - |
| Regression tests | see tests/regression.log | campaign/tests/regression.log |
"""

REPRODUCE = """# Reproduction

From the repository root (pinned .venv; vLLM env at ~/venvs/HarnessAudit-vllm-x86_64; local frozen
Qwen2.5-Coder-7B-Instruct). Use a fresh campaign id. No step launches target executions.

```bash
export BACH_GRAYBOX_CAMPAIGN=graybox_repro_v1
export BACH_TMP_ROOT=/tmp/bach && mkdir -p "$BACH_TMP_ROOT"
G=".venv/bin/python -m multi_agent.research_bach.graybox"
$G export
$G access --gpus 0
$G stat
$G llm --gpus 0,1,2,3
$G a4
$G sim
$G analyze
$G figures
$G synthesize
$G package
python3 scripts/research_bach/validate_graybox_archive.py results/research_bach/$BACH_GRAYBOX_CAMPAIGN/CHATGPT_BACH_GRAYBOX_OBSERVABILITY_AND_HARNESS_LEARNING_REVIEW.zip
```

Standalone check of this archive: `python3 validate_graybox_archive.py <this zip>`.
"""


def build() -> dict:
    entries: dict[str, bytes] = {}
    for p in sorted(CAMPAIGN.rglob("*")):
        if p.is_file() and _keep(p):
            entries["campaign/" + str(p.relative_to(CAMPAIGN))] = p.read_bytes()
    for n in ("reference_outcomes.jsonl", "packet_index.jsonl", "forecast_freeze_registry.json"):
        entries[f"campaign/evaluator_side/{n}"] = (CAMPAIGN / "evaluator" / n).read_bytes()
    for p in sorted((CAMPAIGN / "forecasts/llm").glob("queue*/worker_*")) + sorted((CAMPAIGN / "forecasts/llm").glob("*/queue/worker_*")):
        if p.suffix in (".json", ".log"):
            run = p.parent.parent.name if p.parent.name == "queue" and p.parent.parent.name != "llm" else p.parent.name
            entries[f"campaign/gpu_receipts/{run}/{p.name}"] = p.read_bytes()
    for d in DOCS:
        f = REPO / "docs/research" / f"{d}.md"
        if f.exists():
            entries[f"docs/{d}.md"] = f.read_bytes()
    for p in sorted((REPO / "multi_agent/research_bach/graybox").glob("*.py")):
        entries[f"source/multi_agent/research_bach/graybox/{p.name}"] = p.read_bytes()
    entries["source/tests/test_bach_graybox.py"] = (REPO / "tests/test_bach_graybox.py").read_bytes()
    entries["source/prompts/base_idea.md"] = (REPO / "prompts/base_idea.md").read_bytes()
    entries["validate_graybox_archive.py"] = VALIDATOR.read_bytes()
    entries["CLAIMS.json"] = json.dumps(_claims(), indent=1, sort_keys=True).encode()
    entries["CHECKLIST.md"] = CHECKLIST.encode()
    entries["REPRODUCE.md"] = REPRODUCE.encode()
    man = {k: hashlib.sha256(v).hexdigest() for k, v in sorted(entries.items())}
    tmp = ZIP_PATH.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for k in sorted(entries):
            z.writestr(k, entries[k])
        z.writestr("SHA256SUMS.json", json.dumps(man, indent=0, sort_keys=True))
    tmp.replace(ZIP_PATH)
    res = validate(str(ZIP_PATH))
    out = dict(absolute_archive_path=str(ZIP_PATH), archive_size=ZIP_PATH.stat().st_size, entry_count=len(entries) + 1,
               sha256=hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest(), standalone_validation_result="PASS" if res["valid"] else f"FAIL: {res['reason']}",
               checks=len(res["checks"]))
    (CAMPAIGN / "archive_receipt.json").write_text(json.dumps(out, indent=1))
    return out


def validate(path: str) -> dict:
    spec = importlib.util.spec_from_file_location("validate_graybox_archive", VALIDATOR)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.validate(path)
