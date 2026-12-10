"""The ONLY model-download path in this repository (decision D1). Never called by
preflight, smoke, qualification or any other command.

download(): requires (1) a PI approval file ``model_download.json`` whose subject is
exactly "<model>@<revision>", (2) CONFIRM_DOWNLOAD=YES in the environment, (3) enough free
disk (estimate + 10%). It fetches the pinned revision into the shared Hugging Face cache
with the serving environment's huggingface_hub, and writes a receipt.

validate(): offline check of a cached checkpoint: snapshot present at the revision,
config.json architecture equals the recorded model card, safetensors shard count and
byte total equal the recorded values, and every LFS blob's SHA-256 equals its
content-addressed filename in the HF cache.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

from multi_agent.research_phase1c.common import write

from .qualification import CANDIDATES, disk_estimate, require_approval
from .schemas import OUT

VLLM_PYTHON = Path("/home/ai5377/venvs/HarnessAudit-vllm-x86_64/bin/python")


def _subject(model: str) -> str:
    return f"{model}@{CANDIDATES[model]['observed_main_revision']}"


def download(model: str, *, approvals_root=None, env=None) -> dict:
    env = os.environ if env is None else env
    if model not in CANDIDATES:
        raise ValueError(f"{model} is not a registered candidate")
    require_approval("model_download", _subject(model), approvals_root)
    if env.get("CONFIRM_DOWNLOAD") != "YES":
        raise PermissionError("Set CONFIRM_DOWNLOAD=YES to confirm the approved download")
    disk = disk_estimate(model)
    if not disk["sufficient"]:
        raise RuntimeError(f"Insufficient disk: {disk}")
    rev = CANDIDATES[model]["observed_main_revision"]
    py = str(VLLM_PYTHON) if VLLM_PYTHON.exists() else "python3"
    code = ("import sys; from huggingface_hub import snapshot_download; "
            "print(snapshot_download(sys.argv[1], revision=sys.argv[2], "
            "allow_patterns=['*.json','*.safetensors','*.txt','tokenizer*','*.model']))")
    child = {k: v for k, v in os.environ.items() if k not in {"HF_HUB_OFFLINE",
                                                              "TRANSFORMERS_OFFLINE"}}
    started = time.time()
    proc = subprocess.run([py, "-c", code, model, rev], env=child, capture_output=True,
                          text=True, timeout=6 * 3600)
    receipt = dict(model=model, revision=rev, exit_code=proc.returncode,
                   stdout=proc.stdout[-2000:], stderr=proc.stderr[-4000:],
                   seconds=round(time.time() - started, 1), disk_before=disk,
                   approval_subject=_subject(model))
    write(OUT / "target_qualification" / CANDIDATES[model]["short"] / "download_receipt.json",
          receipt)
    if proc.returncode != 0:
        raise RuntimeError("download failed; see download_receipt.json")
    return receipt


def content_address(snapshot_file: Path) -> str:
    """The Hugging Face content address of a snapshot file: the name of the model-level
    blob the snapshot symlink points to (for LFS files, the SHA-256 of the content).
    Only the FIRST link is followed: some caches store that blob as a further symlink into
    a shared deduplicating store whose file names use a different hash."""
    target = Path(os.readlink(snapshot_file)) if snapshot_file.is_symlink() else snapshot_file
    return target.name


def validate(model: str, *, hash_blobs: bool = True) -> dict:
    from multi_agent.local_inference.model_registry import local_snapshot

    c = CANDIDATES[model]
    snap = local_snapshot(model, c["observed_main_revision"])
    if snap is None:
        return dict(model=model, ok=False, reason="not cached at the recorded revision")
    cfg = json.loads((snap / "config.json").read_text()) if (snap / "config.json").exists() \
        else {}
    shards = sorted(snap.glob("*.safetensors"))
    total = sum(p.stat().st_size for p in shards)
    checks = dict(
        architecture=cfg.get("architectures") == [c["architecture"]],
        layers=cfg.get("num_hidden_layers") == c["layers"],
        kv_heads=cfg.get("num_key_value_heads") == c["kv_heads"],
        shard_count=len(shards) == c["shards"],
        total_bytes=total == c["safetensors_bytes"],
    )
    bad = []
    if hash_blobs:
        for p in shards:
            h = hashlib.sha256()
            with p.open("rb") as f:                   # follows every link to the bytes
                for chunk in iter(lambda: f.read(1 << 24), b""):
                    h.update(chunk)
            if h.hexdigest() != content_address(p):
                bad.append(p.name)
        checks["blob_sha256_match_content_address"] = not bad
    out = dict(model=model, revision=c["observed_main_revision"], snapshot=str(snap),
               checks=checks, mismatched_blobs=bad, ok=all(checks.values()),
               validated_at=time.time())
    write(OUT / "target_qualification" / c["short"] / "model_validation.json", out)
    return out
