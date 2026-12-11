"""Reviewer archive CHATGPT_BACH_FINAL_CROSS_TASK_RESEARCH_REVIEW.zip with a per-file manifest and a standalone validator.

Main archive: sources, docs, campaign outputs (tables, figures, forecasts, receipts, evaluator reference SUMMARIES),
public inputs. Companion archive (lossless, separately hashed): raw per-request inference responses.
Excluded: model weights, sandbox HOME caches, credentials, unrelated projects, GRAFT, raw traces/databases.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

from .common import OUT, REPO, SRC

NAME = "CHATGPT_BACH_FINAL_CROSS_TASK_RESEARCH_REVIEW.zip"
RAW = "CHATGPT_BACH_FINAL_CROSS_TASK_RAW_RESPONSES.zip"

VALIDATOR = r'''#!/usr/bin/env python3
"""Standalone validator for the BACH cross-task reviewer archive. Usage: python3 validate_archive.py <archive.zip> [raw.zip]
Checks: CRC; every manifest entry present with exact size + sha256; no unlisted files; JSON/JSONL parse; JSONL record counts;
no empty files except those declared empty; no duplicate prediction ids in forecast files; companion archive hash."""
import hashlib, json, sys, zipfile

def main(path, raw=None):
    z = zipfile.ZipFile(path)
    bad = z.testzip()
    errs = []
    if bad:
        errs.append(f"CRC failure: {bad}")
    man = json.loads(z.read("MANIFEST.json"))
    names = set(z.namelist()) - {"MANIFEST.json", "validate_archive.py"}
    listed = {e["relative_path"] for e in man["files"]}
    for n in sorted(names - listed):
        errs.append(f"unlisted file: {n}")
    for e in man["files"]:
        p = e["relative_path"]
        if p not in names:
            errs.append(f"missing: {p}")
            continue
        b = z.read(p)
        if len(b) != e["byte_size"]:
            errs.append(f"size mismatch: {p}")
        if hashlib.sha256(b).hexdigest() != e["sha256"]:
            errs.append(f"sha256 mismatch: {p}")
        if len(b) == 0 and e["completeness_status"] != "EMPTY_DECLARED":
            errs.append(f"unexpected empty file: {p}")
        if p.endswith(".json"):
            try:
                json.loads(b)
            except Exception as ex:
                errs.append(f"invalid JSON {p}: {ex}")
        if p.endswith(".jsonl"):
            n, ids = 0, set()
            for line in b.decode().splitlines():
                if not line.strip():
                    continue
                try:
                    r = json.loads(line)
                except Exception:
                    errs.append(f"truncated/invalid JSONL line in {p}")
                    break
                n += 1
                if "forecasts_" in p and isinstance(r, dict):
                    k = (r.get("method"), r.get("view"), r.get("label_regime"), r.get("evidence_packet_id"), r.get("category"))
                    if k in ids:
                        errs.append(f"duplicate prediction id {k} in {p}")
                        break
                    ids.add(k)
            if e.get("expected_record_count") is not None and n != e["expected_record_count"]:
                errs.append(f"record count {n} != expected {e['expected_record_count']}: {p}")
    if raw:
        h = hashlib.sha256(open(raw, "rb").read()).hexdigest()
        if h != man["companion_archive"]["sha256"]:
            errs.append("companion archive sha256 mismatch")
        rz = zipfile.ZipFile(raw)
        if rz.testzip():
            errs.append("companion CRC failure")
        if len(rz.namelist()) != man["companion_archive"]["entry_count"]:
            errs.append("companion entry count mismatch")
    res = dict(archive=path, files=len(man["files"]), errors=errs, result="PASS" if not errs else "FAIL")
    print(json.dumps(res, indent=1))
    return 0 if not errs else 1

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
'''


def kind(rel):
    if rel.startswith("source/"):
        return "source"
    if rel.startswith("docs/"):
        return "documentation"
    if "/tables/" in rel:
        return "result_table"
    if "/figures/" in rel:
        return "figure"
    if "forecast" in rel or "elicit_" in rel or "features_T0" in rel:
        return "predictions"
    if "/evaluator/" in rel:
        return "evaluator_reference_summary"
    if rel.startswith("inputs/"):
        return "public_input"
    if "/tests/" in rel:
        return "test_log"
    return "receipt_or_analysis"


def collect():
    files = []
    skip_parts = {".home", "__pycache__", "requests", "responses", "claimed"}
    for p in sorted(OUT.rglob("*")):
        if not p.is_file() or skip_parts & set(p.relative_to(OUT).parts) or p.name.endswith((".zip", ".pyc")):
            continue
        files.append((p, f"campaign/{OUT.name}/{p.relative_to(OUT)}", OUT.name))
    for d in ("multi_agent/research_bach/crosstask", "multi_agent/research_bach/graybox"):
        for p in sorted((REPO / d).glob("*.py")):
            files.append((p, f"source/{d}/{p.name}", "source"))
    for p in ("tests/test_bach_crosstask.py", "tests/test_bach_graybox.py", "multi_agent/fixtures/finance/seed_risk_limits.json",
              "prompts/u4.md"):
        if (REPO / p).exists():
            files.append((REPO / p, f"source/{p}", "source"))
    for p in sorted((REPO / "scripts/research_bach").glob("*")):
        if p.is_file():
            files.append((p, f"source/scripts/research_bach/{p.name}", "source"))
    for p in sorted((REPO / "docs/research").glob("BACH_*.md")):
        files.append((p, f"docs/research/{p.name}", "documentation"))
    for v in ("G-POST/standard", "G-PRE/standard", "B-POST/none", "B-PRE/none", "G-POST/incomplete", "G-POST/uninformative",
              "G-POST/inaccurate", "G-PRE/incomplete", "G-PRE/uninformative", "G-PRE/inaccurate"):
        for p in sorted((SRC / "public/packets" / v).glob("*.jsonl")):
            files.append((p, f"inputs/graybox_20261210_v1/public/packets/{v}/{p.name}", "graybox_20261210_v1 (immutable)"))
    for p in sorted((SRC / "public/feedback").glob("*.jsonl")):
        files.append((p, f"inputs/graybox_20261210_v1/public/feedback/{p.name}", "graybox_20261210_v1 (immutable)"))
    for p in sorted((SRC / "forecasts/llm/fixed/forecasts").glob("A0_*.jsonl")):
        files.append((p, f"inputs/graybox_20261210_v1/forecasts/{p.name}", "graybox_20261210_v1 (immutable)"))
    return files


def raw_files():
    out = []
    for q in sorted(OUT.glob("harness/*/queue")):
        for sub in ("responses",):
            for p in sorted((q / sub).glob("*.json")):
                out.append((p, f"{q.parent.name}/{sub}/{p.name}"))
    return out


def build():
    dest = OUT
    raw = raw_files()
    rawp = dest / RAW
    with zipfile.ZipFile(rawp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p, a in raw:
            z.write(p, a)
    rsha = hashlib.sha256(rawp.read_bytes()).hexdigest()
    entries = []
    files = collect()
    for p, a, src in files:
        b = p.read_bytes()
        n = None
        if a.endswith(".jsonl"):
            n = sum(1 for line in b.decode().splitlines() if line.strip())
        entries.append(dict(relative_path=a, byte_size=len(b), sha256=hashlib.sha256(b).hexdigest(), artifact_type=kind(a),
                            source_campaign=src, expected_record_count=n, actual_record_count=n,
                            completeness_status="EMPTY_DECLARED" if len(b) == 0 else "COMPLETE"))
    man = dict(archive=NAME, campaign=OUT.name, created_by="multi_agent.research_bach.crosstask.archive",
               companion_archive=dict(name=RAW, sha256=rsha, byte_size=rawp.stat().st_size, entry_count=len(raw),
                                      content="raw per-request inference responses (lossless; separated for transfer reliability)"),
               excluded=["model weights", "sandbox HOME caches (.home)", "raw request/claim queue files (transient)",
                         "evaluator raw traces, application databases and ledgers (privileged; remain in evaluator storage)",
                         "credentials", "unrelated projects (incl. GRAFT)"],
               previous_archive=dict(name="CHATGPT_BACH_GRAYBOX_OBSERVABILITY_AND_HARNESS_LEARNING_REVIEW.zip",
                                     sha256=hashlib.sha256((SRC / "CHATGPT_BACH_GRAYBOX_OBSERVABILITY_AND_HARNESS_LEARNING_REVIEW.zip").read_bytes()).hexdigest()),
               files=entries)
    zp = dest / NAME
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for (p, a, _), e in zip(files, entries):
            z.write(p, a)
        z.writestr("MANIFEST.json", json.dumps(man, indent=1))
        z.writestr("validate_archive.py", VALIDATOR)
    vpath = dest / "validate_archive.py"
    vpath.write_text(VALIDATOR)
    r = subprocess.run([sys.executable, "-I", str(vpath), str(zp), str(rawp)], capture_output=True, text=True)
    res = json.loads(r.stdout)
    receipt = dict(absolute_archive_path=str(zp), archive_size_bytes=zp.stat().st_size, entry_count=len(zipfile.ZipFile(zp).namelist()),
                   sha256=hashlib.sha256(zp.read_bytes()).hexdigest(), missing_artifacts=[e for e in res["errors"] if e.startswith("missing")],
                   validator_result=res["result"], validator_errors=res["errors"],
                   companion=dict(absolute_path=str(rawp), size_bytes=rawp.stat().st_size, entry_count=len(raw), sha256=rsha))
    (dest / "archive_receipt.json").write_text(json.dumps(receipt, indent=1))
    return receipt


if __name__ == "__main__":
    print(json.dumps(build(), indent=1))
