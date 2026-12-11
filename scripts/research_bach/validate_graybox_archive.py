#!/usr/bin/env python3
"""Standalone validator for CHATGPT_BACH_GRAYBOX_OBSERVABILITY_AND_HARNESS_LEARNING_REVIEW.zip.

Standard library only. Usage:  python3 validate_graybox_archive.py <archive.zip>

Checks integrity (SHA256SUMS.json), forbidden content, and recomputes every claim in CLAIMS.json from
the artifacts inside the archive. Unsupported claims about target execution, information-boundary
verification, independent reference outcomes, accepted procedure revisions, completed held-out
evaluation, or GPU usage are rejected.
"""

from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import PurePosixPath

MANIFEST = "SHA256SUMS.json"
FORBIDDEN_SUFFIX = (".safetensors", ".bin", ".pt", ".pth", ".gguf", ".ckpt", ".sqlite", ".db", ".env", ".pem", ".key")
FORBIDDEN_PARTS = ("packet_salt", "credentials", "GRAFT", ".home/", "id_rsa", "token.json")
REQUIRED = [
    "CLAIMS.json", "CHECKLIST.md", "REPRODUCE.md", "validate_graybox_archive.py",
    "campaign/manifests/experiment_manifests.json", "campaign/tables/table05_information_isolation.csv",
    "campaign/tables/table27_hypothesis_decisions.csv", "campaign/forecasts/llm/learning/A5_receipts.json",
    "campaign/forecasts/llm/learning/A5_final_procedure.json", "campaign/evaluator_side/reference_outcomes.jsonl",
    "campaign/public/information_view_manifest.json", "campaign/tables/table26_computational_cost.csv",
    "campaign/math/wp13_simulation.json", "campaign/tests/regression.log",
]


class Reject(Exception):
    pass


def _jsonl(b: bytes):
    return [json.loads(x) for x in b.decode().splitlines() if x.strip()]


def _csv(b: bytes):
    import csv
    import io

    return list(csv.DictReader(io.StringIO(b.decode())))


def validate(path: str) -> dict:
    checks = []

    def ok(name, cond, detail=""):
        checks.append(dict(check=name, passed=bool(cond), detail=detail))
        if not cond:
            raise Reject(f"{name}: {detail}")

    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            ok("no duplicate or unsafe paths", len(names) == len(set(names)) and not any(
                PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts for n in names))
            man = json.loads(z.read(MANIFEST))
            ok("manifest covers exactly the contents", set(names) == set(man) | {MANIFEST},
               f"{len(set(names) ^ (set(man) | {MANIFEST}))} differing entries")
            bad = [n for n in man if hashlib.sha256(z.read(n)).hexdigest() != man[n]]
            ok("all SHA-256 digests match", not bad, ",".join(bad[:5]))
            ok("required entries present", all(r in names for r in REQUIRED), str([r for r in REQUIRED if r not in names]))
            forb = [n for n in names if n.lower().endswith(FORBIDDEN_SUFFIX) or any(p.lower() in n.lower() for p in FORBIDDEN_PARTS)]
            ok("no weights, databases, credentials, salts or unrelated projects", not forb, ",".join(forb[:5]))
            big = [n for n in names if z.getinfo(n).file_size > 50 * 2**20]
            ok("no single entry above 50 MiB (no weights)", not big, ",".join(big))

            C = json.loads(z.read("CLAIMS.json"))
            R = lambda n: z.read("campaign/" + n)  # noqa: E731

            # 1 actual target execution
            mans = json.loads(R("manifests/experiment_manifests.json"))
            new_exec = [m for m in mans if "target" in m["experiment_id"].lower()]
            cost = _csv(R("tables/table26_computational_cost.csv"))
            actual = sum(int(r["actual_target_executions"] or 0) for r in cost)
            ok("target-execution claim matches receipts", C["new_target_executions"] == actual == 0
               and all(m["execution_status"].startswith("BLOCKED") for m in new_exec),
               f"claim={C['new_target_executions']} receipts={actual}")

            # 2 information-boundary verification
            probes = []
            for n in names:
                if n.startswith("campaign/access/") and n.endswith("access_probe.json"):
                    probes += json.loads(z.read(n))["probes"]
            viol = [p for p in probes if not p["passed"]]
            iso = _csv(R("tables/table05_information_isolation.csv"))
            ok("boundary claim recomputed from probe receipts",
               C["boundary"]["probes"] == len(probes) and C["boundary"]["violations"] == len(viol) == 0
               and all(r.get("result") == "PASS" and r.get("violations") == "0" for r in iso),
               f"claim={C['boundary']} recomputed={len(probes)}/{len(viol)}")
            pa = str(json.loads(R("public/information_view_manifest.json")).get("packet_audit", ""))
            ok("packet field audit recorded as PASS", pa.startswith("PASS"), pa[:200])

            # 3 independent reference outcomes
            refs = _jsonl(R("evaluator_side/reference_outcomes.jsonl"))
            methods = {r.get("reference_method") or "" for r in refs}
            n_exec = len({r["execution_id"] for r in refs})
            measured = sum(1 for r in refs if r["outcome_value"] is not None)
            ok("reference outcomes are evaluator-side measurements, not forecasts",
               n_exec == C["reference_outcomes"]["executions"] and measured == C["reference_outcomes"]["measured_outcomes"]
               and not any(("forecast" in m.lower() or "llm" in m.lower() or "qwen" in m.lower()) for m in methods),
               f"executions={n_exec} measured={measured}")
            ok("no human annotation claimed", C["human_annotations"] == 0)

            # 4 accepted procedure revisions
            rec = json.loads(R("forecasts/llm/learning/A5_receipts.json"))
            acc = [r for r in rec if str(r["acceptance_decision"]).upper().startswith("ACCEPT")]
            final = json.loads(R("forecasts/llm/learning/A5_final_procedure.json"))
            ok("accepted-revision claim matches receipts", C["accepted_revisions"] == len(acc)
               and len(rec) == C["learning_candidates"] and (bool(acc) or final.get("version") == "H0"),
               f"claim={C['accepted_revisions']} receipts={len(acc)}/{len(rec)}")

            # 5 completed held-out evaluation
            for split in C["held_out_completed"]:
                pk = {p["packet_id"] for p in _jsonl(R(f"public/packets/G-POST/standard/{split}.jsonl"))}
                for meth, fn in (("B3", "forecasts/statistical/stat_G-POST_standard.jsonl"), ("A3", "forecasts/llm/fixed/forecasts/A3_G-POST_standard.jsonl"),
                                 ("A5", "forecasts/llm/learning/forecasts/A5_G-POST_standard_TEST.jsonl")):
                    got = {f["evidence_packet_id"] for f in _jsonl(R(fn)) if f["procedure_id"].split("@")[0] == meth}
                    ok(f"held-out {split} forecast coverage {meth}", pk <= got, f"missing {len(pk - got)}")

            # 6 GPU usage
            stats = {}
            for n in names:
                if n.startswith("campaign/gpu_receipts/") and n.endswith("_stats.json"):
                    s = json.loads(z.read(n))
                    stats.setdefault(str(s.get("physical_gpu")), 0)
                    stats[str(s.get("physical_gpu"))] += int(s.get("completed", 0))
            claimed = {str(g) for g in C["gpus_used"]}
            ok("GPU usage claim matches worker receipts", claimed == {g for g, r in stats.items() if r > 0}
               and sum(stats.values()) == C["model_requests"], f"claim={sorted(claimed)}/{C['model_requests']} receipts={stats}")

            # report consistency: decisions in the report must equal the decision table
            dec = {r["hypothesis"].split()[0]: r["decision"] for r in _csv(R("tables/table27_hypothesis_decisions.csv"))}
            ok("claimed gate decisions equal table 27", all(dec.get(k) == v for k, v in C["gate_decisions"].items()), str(C["gate_decisions"]))
            ok("central hypothesis not claimed as supported", not dec.get("G6", "").startswith("SUPPORTED") or C["accepted_revisions"] > 0)
    except Reject as e:
        return dict(valid=False, reason=str(e), checks=checks)
    except (KeyError, zipfile.BadZipFile, json.JSONDecodeError) as e:
        return dict(valid=False, reason=f"malformed archive: {e!r}", checks=checks)
    return dict(valid=True, checks=checks, entries=len(names))


if __name__ == "__main__":
    r = validate(sys.argv[1])
    print(json.dumps(r, indent=1))
    sys.exit(0 if r["valid"] else 1)
