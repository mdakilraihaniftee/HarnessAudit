"""Operator side: bundle snapshot, sandboxed jobs, GPU workers on arbitrary physical GPU subsets,
resource accounting (serving-process memory via nvidia-smi polling)."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from ..graybox import sandbox
from ..graybox.campaign import UV_PY, VLLM_PY
from .common import OUT, REPO, wjson

GRAYBOX = REPO / "multi_agent/research_bach/graybox"
CROSSTASK = REPO / "multi_agent/research_bach/crosstask"
BUNDLE_FILES = [(GRAYBOX, m) for m in ("common.py", "features.py", "sandbox.py", "access_probe.py", "llmforecast.py",
                                        "procedures.py", "statforecast.py")] + \
               [(CROSSTASK, m) for m in ("typed.py", "forecaster.py", "aggregate.py", "nondet.py")]
MODELS = {
    "qwen2.5-coder-7b-instruct": dict(path=Path("/scratch/ai5377/harness2-qwen/models/qwen2.5-coder-7b-instruct"),
                                      hf_id="Qwen/Qwen2.5-Coder-7B-Instruct",
                                      revision="c03e6d358207e414f1eca0bb1891e29f1db0e242"),
    "qwen3-coder-30b-a3b-fp8": dict(path=Path("/scratch/ai5377/harness2-qwen/models/qwen3-coder-30b-a3b-fp8"),
                                    hf_id="Qwen/Qwen3-Coder-30B-A3B-Instruct-FP8",
                                    revision="dcaee4d4dfc5ee71ad501f01f530e5652438fde0"),
}


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def bundle() -> Path:
    files = {m: sha_file(d / m) for d, m in BUNDLE_FILES if (d / m).exists()}
    tag = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()[:12]
    dest = OUT / "bundle" / tag
    if not dest.exists():
        tmp = OUT / "bundle" / f".{tag}.tmp"
        tmp.mkdir(parents=True, exist_ok=True)
        for d, m in BUNDLE_FILES:
            if (d / m).exists():
                shutil.copy2(d / m, tmp / m)
        # verify the copies byte-for-byte before publishing (guards against copying a file mid-write)
        for m, h in files.items():
            if sha_file(tmp / m) != h or (tmp / m).stat().st_size == 0:
                raise RuntimeError(f"bundle copy of {m} is empty or changed during copy")
        wjson(tmp / "BUNDLE_MANIFEST.json", dict(files=files, tag=tag, note="Forecaster processes import ONLY these files."))
        tmp.rename(dest)
    return dest


def run_sandboxed(name, module, entry, *, read_dirs, out_dir: Path, env_extra: dict, gpu=None, model=None, wait=True):
    b = bundle()
    out_dir.mkdir(parents=True, exist_ok=True)
    home = out_dir / ".home"
    home.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="bx_", dir=os.environ.get("BACH_TMP_ROOT", "/tmp")))
    roots = [str(UV_PY)] + ([str(VLLM_PY.parent.parent)] if gpu is not None else [str(REPO / ".venv")])
    pol = sandbox.policy(interpreter_roots=roots, model_dir=MODELS[model]["path"] if gpu is not None else None,
                         bundle_dir=b, packet_dirs=[str(x) for x in read_dirs], out_dir=out_dir, home=home, tmp=tmp)
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "LANG", "LC_ALL", "TERM")}
    env.update(HOME=str(home), TMPDIR=str(tmp), BACH_BUNDLE=str(b), BACH_OUT=str(out_dir), PYTHONDONTWRITEBYTECODE="1",
               PYTHONNOUSERSITE="1", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", VLLM_NO_USAGE_STATS="1",
               DO_NOT_TRACK="1", OMP_NUM_THREADS="4", TOKENIZERS_PARALLELISM="false")
    if gpu is not None:
        env["CUDA_VISIBLE_DEVICES"] = str(gpu)
    env.update(env_extra)
    py = str(VLLM_PY) if gpu is not None else str(REPO / ".venv/bin/python")
    argv = [py, "-I", "-c", f"import sys; sys.path.insert(0, {str(b)!r}); import {module}; {module}.{entry}()"]
    proc = sandbox.launch(argv, pol=pol, env=env, log_path=out_dir / f"{name}.log")
    receipt = dict(name=name, module=module, entry=entry, bundle=b.name, policy=pol, gpu=gpu, model=model,
                   started=time.time(), pid=proc.pid)
    wjson(out_dir / f"{name}.launch.json", receipt)
    if wait:
        rc = proc.wait()
        receipt.update(returncode=rc, ended=time.time())
        wjson(out_dir / f"{name}.launch.json", receipt)
        if rc != 0:
            raise RuntimeError(f"sandboxed job {name} failed rc={rc}; see {out_dir / (name + '.log')}")
    return proc


class GpuPoller:
    """Samples per-process GPU memory and utilization for OWNED worker pids (serving processes, incl. the
    vLLM engine subprocess, found as descendants of the worker pid)."""

    def __init__(self, procs_by_gpu: dict, path: Path, period=5.0):
        self.procs, self.path, self.period = procs_by_gpu, path, period
        self.peak = {g: 0 for g in procs_by_gpu}
        self.util = {g: [] for g in procs_by_gpu}
        self.stop_ev = threading.Event()
        self.t = threading.Thread(target=self.loop, daemon=True)

    def descendants(self, pid):
        out = {pid}
        try:
            kids = subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True).stdout.split()
        except Exception:  # noqa: BLE001
            kids = []
        for k in kids:
            out |= self.descendants(int(k))
        return out

    def loop(self):
        while not self.stop_ev.is_set():
            try:
                apps = subprocess.run(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader,nounits"],
                                      capture_output=True, text=True, timeout=20).stdout.strip().splitlines()
                uu = subprocess.run(["nvidia-smi", "--query-gpu=index,uuid,utilization.gpu", "--format=csv,noheader,nounits"],
                                    capture_output=True, text=True, timeout=20).stdout.strip().splitlines()
                uuid2idx = {}
                for line in uu:
                    i, u, ut = [x.strip() for x in line.split(",")]
                    uuid2idx[u] = int(i)
                    if int(i) in self.util:
                        self.util[int(i)].append(float(ut))
                for g, p in self.procs.items():
                    mine = self.descendants(p.pid)
                    mem = sum(int(m) for u, pid, m in (x.split(", ") for x in apps) if int(pid) in mine and uuid2idx.get(u) == g)
                    self.peak[g] = max(self.peak[g], mem)
            except Exception:  # noqa: BLE001
                pass
            self.stop_ev.wait(self.period)

    def start(self):
        self.t.start()
        return self

    def stop(self):
        self.stop_ev.set()
        self.t.join(timeout=30)
        rec = {str(g): dict(peak_serving_memory_mib=self.peak[g],
                            mean_utilization_pct=(sum(self.util[g]) / len(self.util[g])) if self.util[g] else None,
                            samples=len(self.util[g])) for g in self.procs}
        wjson(self.path, rec)
        return rec


def gpus_usable(gpus):
    """Refuse (never kill) if a requested GPU holds another process or the shared vLLM ports are live."""
    smi = subprocess.run(["nvidia-smi", "--query-gpu=index,memory.used", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True).stdout.strip().splitlines()
    used = {int(a): int(b) for a, b in (x.split(", ") for x in smi)}
    busy = [g for g in gpus if used.get(g, 1e9) > 1024]
    ports = subprocess.run(["bash", "-c", "ss -ltn | grep -cE ':820[0-3] ' || true"], capture_output=True, text=True).stdout.strip()
    return dict(ok=not busy and ports in ("0", ""), busy=busy, shared_ports_listening=ports)


def start_workers(qdir: Path, gpus, model="qwen2.5-coder-7b-instruct"):
    chk = gpus_usable(gpus)
    if not chk["ok"]:
        raise RuntimeError(f"GPUs not usable (refusing, not killing): {chk}")
    procs = {}
    for g in gpus:
        procs[g] = run_sandboxed(f"worker_gpu{g}", "llmforecast", "worker_main", read_dirs=[], out_dir=qdir,
                                 env_extra=dict(BACH_WORKER=f"gpu{g}", BACH_PHYSICAL_GPU=str(g),
                                                BACH_MODEL_DIR=str(MODELS[model]["path"])),
                                 gpu=g, model=model, wait=False)
    poller = GpuPoller(procs, qdir / "gpu_poll.json").start()
    wjson(qdir / "workers.json", dict(gpus=list(gpus), model=model, model_meta={k: str(v) for k, v in MODELS[model].items()},
                                      pids={str(g): p.pid for g, p in procs.items()}, started=time.time()))
    return procs, poller


def stop_workers(qdir: Path, procs, poller, timeout=900):
    (qdir / "STOP").write_text("stop")
    status = {}
    for g, p in procs.items():
        try:
            rc = p.wait(timeout=timeout)
        except Exception:  # noqa: BLE001  -- only our own worker pid
            p.terminate()
            rc = p.wait(timeout=120)
        status[str(g)] = dict(pid=p.pid, returncode=rc)
    (qdir / "STOP").unlink()
    mem = poller.stop()
    w = json.loads((qdir / "workers.json").read_text())
    w.update(stopped=time.time(), cleanup=status, memory=mem)
    wjson(qdir / "workers.json", w)
    return status
