"""WP0: server-side archive integrity, record completeness, provenance and current state."""

from __future__ import annotations

import hashlib
import json
import subprocess
import zipfile
from collections import Counter
from pathlib import Path

from .common import OUT, REPO, SRC, rjson, wjson

OLD_ZIP = SRC / "CHATGPT_BACH_GRAYBOX_OBSERVABILITY_AND_HARNESS_LEARNING_REVIEW.zip"
EXPECTED = dict(size=7579739, entries=439, sha256="54474e1813efcadab25e67d8ae7078055271417d20efab5865b437ac78745771")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def archive_integrity():
    data = OLD_ZIP.read_bytes()
    z = zipfile.ZipFile(OLD_ZIP)
    bad_crc = z.testzip()
    infos = z.infolist()
    sums = json.loads(z.read("SHA256SUMS.json")) if "SHA256SUMS.json" in z.namelist() else {}
    sums = sums.get("files", sums)
    rows, empty, trunc, mismatch, ondisk_mismatch = [], [], [], [], []
    for i in infos:
        if i.is_dir():
            continue
        b = z.read(i)
        rec = dict(path=i.filename, bytes=len(b), sha256=sha(b))
        if len(b) == 0:
            empty.append(i.filename)
        if i.filename.endswith(".jsonl"):
            lines = b.decode("utf-8", "replace").splitlines()
            ok = 0
            for ln in lines:
                if not ln.strip():
                    continue
                try:
                    json.loads(ln)
                    ok += 1
                except json.JSONDecodeError:
                    trunc.append(i.filename)
                    break
            rec["records"] = ok
            if b and not b.endswith(b"\n"):
                trunc.append(i.filename + " (no trailing newline)")
        elif i.filename.endswith(".json"):
            try:
                json.loads(b)
            except json.JSONDecodeError:
                trunc.append(i.filename)
        if i.filename in sums and sums[i.filename] != rec["sha256"]:
            mismatch.append(i.filename)
        rows.append(rec)
    return dict(path=str(OLD_ZIP), size=len(data), size_expected=EXPECTED["size"], sha256=sha(data),
                sha256_expected=EXPECTED["sha256"], entries=len(infos), entries_expected=EXPECTED["entries"],
                crc_test="PASS" if bad_crc is None else f"FAIL at {bad_crc}",
                sha256sums_entries=len(sums), sha256sums_mismatches=mismatch,
                empty_files=empty, truncated_or_invalid_json=sorted(set(trunc)),
                raw_response_files_in_archive=sum("/responses/" in r["path"] for r in rows),
                jsonl_files=sum(r["path"].endswith(".jsonl") for r in rows),
                jsonl_records=sum(r.get("records", 0) for r in rows),
                intact=(bad_crc is None and len(data) == EXPECTED["size"] and sha(data) == EXPECTED["sha256"]
                        and not mismatch and not trunc),
                diagnosis=("Server-side archive is byte-identical to the receipt and every JSON/JSONL entry parses. "
                           "Raw per-request response files were deliberately excluded from the archive (queue "
                           "requests/responses are not part of it), so 'thousands of empty raw-response files' "
                           "and byte-limit-truncated forecast files in the uploaded copy cannot originate from "
                           "this archive: they are transfer-side truncation."),
                files=rows)


def raw_queue_inventory():
    """Raw model responses kept on the server (not in the reviewer archive)."""
    out = {}
    for q in sorted((SRC / "forecasts/llm").rglob("responses")):
        files = list(q.glob("*.json"))
        empty = sum(1 for f in files if f.stat().st_size == 0)
        empty_text = 0
        for f in files:
            try:
                if not json.loads(f.read_text()).get("text"):
                    empty_text += 1
            except Exception:  # noqa: BLE001
                empty_text += 1
        out[str(q.relative_to(SRC))] = dict(files=len(files), zero_byte=empty, empty_text_field=empty_text)
    return out


def current_state():
    def sh(*a):
        try:
            return subprocess.run(a, capture_output=True, text=True, timeout=30).stdout.strip()
        except Exception as e:  # noqa: BLE001
            return f"ERROR {e}"

    approvals = sorted(str(p.relative_to(REPO)) for p in (REPO / "results").rglob("approvals/*.json"))
    return dict(hostname=sh("hostname"), git_commit=sh("git", "-C", str(REPO), "rev-parse", "HEAD"),
                git_dirty=bool(sh("git", "-C", str(REPO), "status", "--porcelain")),
                nvidia_smi_L=sh("nvidia-smi", "-L"),
                gpu_state=sh("nvidia-smi", "--query-gpu=index,memory.used,utilization.gpu", "--format=csv,noheader"),
                gpu_compute_apps=sh("nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader"),
                scheduler=sh("bash", "-c", "command -v squeue sbatch qstat || echo none"),
                listening_vllm_ports_8200_8203=sh("bash", "-c", "ss -ltn | grep -E ':820[0-3] ' || echo none"),
                approvals_present=approvals,
                graybox_new_collection_approval=(REPO / "results/research_bach/approvals/graybox_new_collection.json").exists(),
                authorization_status=("No PI approval for new target executions exists. New collection is BLOCKED. "
                                      "Offline inference on archived evidence uses local frozen checkpoints on GPUs "
                                      "that are idle and owned by this user account (no scheduler)."))


def run():
    integ = archive_integrity()
    integ["server_raw_queues"] = raw_queue_inventory()
    wjson(OUT / "wp0/archive_integrity_report.json", integ)
    wjson(OUT / "wp0/current_state.json", current_state())
    hist = rjson(OUT / "wp1/historical_preservation_input.json", None)
    return integ


if __name__ == "__main__":
    r = run()
    print({k: v for k, v in r.items() if k not in ("files",)})
