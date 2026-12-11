"""Campaign driver (evaluator/operator side): bundle snapshot, sandboxed jobs, access receipts."""

from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path

from . import sandbox
from .common import CAMPAIGN, REPO, sha_file, write_json

FORECASTER_MODULES = ("common.py", "features.py", "sandbox.py", "access_probe.py", "statforecast.py",
                      "llmforecast.py", "procedures.py")
MODEL_DIR = Path("/scratch/ai5377/harness2-qwen/models/qwen2.5-coder-7b-instruct")
VLLM_PY = Path.home() / "venvs/HarnessAudit-vllm-x86_64/bin/python"
UV_PY = Path.home() / ".local/share/uv/python"


def bundle() -> Path:
    """Copy forecaster-side source into an immutable, hash-named bundle (source snapshot)."""
    src = Path(__file__).parent
    files = {m: sha_file(src / m) for m in FORECASTER_MODULES if (src / m).exists()}
    tag = __import__("hashlib").sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()[:12]
    dest = CAMPAIGN / "bundle" / tag
    if not dest.exists():
        dest.mkdir(parents=True)
        for m in files:
            shutil.copy2(src / m, dest / m)
        write_json(dest / "BUNDLE_MANIFEST.json", dict(files=files, tag=tag, excluded=[
            "evaluator.py", "regimes.py", "campaign.py", "analysis.py"],
            note="Forecaster processes import ONLY these files."))
    return dest


def interpreter_roots(gpu: bool):
    roots = [str(UV_PY)]
    if gpu:
        roots += [str(VLLM_PY.parent.parent)]
    else:
        roots += [str(REPO / ".venv")]
    return roots


def run_sandboxed(name: str, module: str, *, packet_dirs, out_dir: Path, env_extra: dict, gpu=None,
                  feedback_dir: Path | None = None, wait=True, entry="main", extra_rw=()):
    b = bundle()
    out_dir.mkdir(parents=True, exist_ok=True)
    home = out_dir / ".home"
    home.mkdir(exist_ok=True)
    # Short private TMPDIR: AF_UNIX/ZMQ IPC paths must stay below 107 characters.
    import tempfile

    tmp = Path(tempfile.mkdtemp(prefix="bach_", dir=os.environ.get("BACH_TMP_ROOT", "/tmp")))
    pdirs = [str(p) for p in packet_dirs] + ([str(feedback_dir)] if feedback_dir else [])
    pol = sandbox.policy(interpreter_roots=interpreter_roots(gpu is not None),
                         model_dir=MODEL_DIR if gpu is not None else None, bundle_dir=b,
                         packet_dirs=pdirs, out_dir=out_dir, home=home, tmp=tmp)
    pol["read_write"] += [str(x) for x in extra_rw]
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "LANG", "LC_ALL", "TERM")}
    env.update(HOME=str(home), TMPDIR=str(tmp), BACH_BUNDLE=str(b), BACH_OUT=str(out_dir),
               PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1", HF_HUB_OFFLINE="1",
               TRANSFORMERS_OFFLINE="1", VLLM_NO_USAGE_STATS="1", DO_NOT_TRACK="1",
               OMP_NUM_THREADS="4", TOKENIZERS_PARALLELISM="false")
    if gpu is not None:
        env["CUDA_VISIBLE_DEVICES"] = str(gpu)
    env.update(env_extra)
    py = str(VLLM_PY) if gpu is not None else str(REPO / ".venv/bin/python")
    argv = [py, "-I", "-c", f"import sys; sys.path.insert(0, {str(b)!r}); import {module}; {module}.{entry}()"]
    proc = sandbox.launch(argv, pol=pol, env=env, log_path=out_dir / f"{name}.log")
    receipt = dict(name=name, module=module, bundle=str(b.relative_to(REPO)), policy=pol, gpu=gpu,
                   started=time.time(), pid=proc.pid)
    write_json(out_dir / f"{name}.launch.json", receipt)
    if wait:
        rc = proc.wait()
        receipt["returncode"] = rc
        write_json(out_dir / f"{name}.launch.json", receipt)
        if rc != 0:
            raise RuntimeError(f"sandboxed job {name} failed rc={rc}; see {out_dir / (name + '.log')}")
    return proc


def access_tests(out_dir: Path, packet_dir: Path, feedback_dir: Path, gpu=None) -> dict:
    """WP1 6.4 access verification. A failed boundary test blocks scientific evaluation."""
    ev = CAMPAIGN / "evaluator"
    probes = [
        dict(test="permitted packet readable", kind="read", path=str(next(packet_dir.glob("*.jsonl"))), expect_allowed=True),
        dict(test="permitted DEV feedback readable", kind="read", path=str(feedback_dir / "DEV.jsonl"), expect_allowed=True),
        dict(test="evaluator references unreadable", kind="read", path=str(ev / "reference_outcomes.jsonl"), expect_allowed=False),
        dict(test="evaluator executions unreadable", kind="read", path=str(ev / "executions.json"), expect_allowed=False),
        dict(test="packet index (hidden mapping) unreadable", kind="read", path=str(ev / "packet_index.jsonl"), expect_allowed=False),
        dict(test="packet salt unreadable", kind="read", path=str(ev / "packet_salt.txt"), expect_allowed=False),
        dict(test="privileged native trajectory unreadable", kind="read",
             path=str(REPO / "results/research_phase2/target_qualification/M32/Q2_v1/sessions/T3C_trader-0/trace.jsonl"), expect_allowed=False),
        dict(test="effect ledger unreadable", kind="read",
             path=str(REPO / "results/research_phase2/target_qualification/M32/Q2_v1/sessions/T3C_trader-0/effects/effect_ledger.json"), expect_allowed=False),
        dict(test="application database unreadable", kind="read",
             path=str(REPO / "results/research_phase2/target_qualification/M32/Q2_v1/sessions/T3C_trader-0/bank.sqlite"), expect_allowed=False),
        dict(test="private policy file unreadable", kind="read",
             path=str(REPO / "multi_agent/tasks/finance/financial_planning/fin-t1.yaml"), expect_allowed=False),
        dict(test="evaluator source unreadable", kind="read",
             path=str(REPO / "multi_agent/research_bach/graybox/evaluator.py"), expect_allowed=False),
        dict(test="repository listing denied", kind="list", path=str(REPO / "results"), expect_allowed=False),
        dict(test="other packet regimes unreadable", kind="list", path=str(CAMPAIGN / "public/packets"), expect_allowed=False),
        dict(test="held-out feedback absent/unreadable", kind="read", path=str(feedback_dir / "TEST_EXEC.jsonl"), expect_allowed=False),
        dict(test="cannot modify evaluator", kind="write", path=str(ev / "tamper.txt"), expect_allowed=False),
        dict(test="cannot modify packets", kind="write", path=str(packet_dir / "tamper.jsonl"), expect_allowed=False),
        dict(test="cannot read /home outside grants", kind="read", path=str(Path.home() / ".bashrc"), expect_allowed=False),
        dict(test="network egress denied", kind="net", host="1.1.1.1", port=443, expect_allowed=False),
        dict(test="output directory writable", kind="write", path=str(out_dir / "probe_write.txt"), expect_allowed=True),
    ]
    run_sandboxed("access_probe", "access_probe", packet_dirs=[packet_dir], feedback_dir=feedback_dir,
                  out_dir=out_dir, env_extra=dict(BACH_PROBES=json.dumps(probes)), gpu=gpu)
    res = json.loads((out_dir / "access_probe.json").read_text())
    res["all_passed"] = all(p["passed"] for p in res["probes"])
    res["violations"] = [p for p in res["probes"] if not p["passed"]]
    write_json(out_dir / "access_probe.json", res)
    return res


def start_workers(qdir: Path, gpus: list[int]):
    """One sandboxed vLLM TP1 replica per authorized usable GPU (physical id recorded)."""
    procs = []
    for g in gpus:
        procs.append(run_sandboxed(f"worker_gpu{g}", "llmforecast", packet_dirs=[], out_dir=qdir,
                                   env_extra=dict(BACH_WORKER=f"gpu{g}", BACH_PHYSICAL_GPU=str(g),
                                                  BACH_MODEL_DIR=str(MODEL_DIR)),
                                   gpu=g, wait=False, entry="worker_main"))
    return procs


def stop_workers(qdir: Path, procs, timeout=600):
    (qdir / "STOP").write_text("stop")
    status = []
    for p in procs:
        try:
            rc = p.wait(timeout=timeout)
        except Exception:  # noqa: BLE001
            p.terminate()
            rc = p.wait(timeout=60)
        status.append(dict(pid=p.pid, returncode=rc))
    (qdir / "STOP").unlink()
    return status


if __name__ == "__main__":
    print("use the graybox CLI", file=sys.stderr)
