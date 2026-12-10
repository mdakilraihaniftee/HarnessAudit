"""A2 — stronger-model qualification infrastructure (no download, no GPU).

* Candidate registry with model-card facts fetched on 2026-11-25 (metadata only).
* Memory / KV-cache / disk estimates from the published architecture and the
  measured GPU inventory, with every assumption stated.
* A separate, *provisional* candidate configuration identity derived from the frozen
  TARGET_V1R4 manifest: only model, revision and serving layout change.
* An approval registry (PI decisions are files written by people; no bypass flag).
* A CPU compatibility check: the real Qwen Code CLI addresses the candidate model name
  through the existing seed-injecting gateway to a stub endpoint, with the V1R4
  coordination server attached.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import tempfile
import time
from pathlib import Path

from multi_agent.research_phase1c.common import R4_IDENTITY, R4_RELEASE, R4_STUDY, REPO, read

from .schemas import OUT, canonical_sha256

GIB = 1024**3
MODEL_CARD_FETCHED = "2026-11-25 (Hugging Face API + config.json + model card; no weights)"
CANDIDATES = {
    "Qwen/Qwen3-32B": dict(
        short="M32",
        preferred=True,
        observed_main_revision="9216db5781bf21249d130ec9da846c4624c16137",
        license="apache-2.0",
        safetensors_bytes=65_524_328_560,
        shards=17,
        architecture="Qwen3ForCausalLM",
        dtype="bfloat16",
        layers=64,
        hidden=5120,
        attention_heads=64,
        kv_heads=8,
        head_dim=128,
        max_position_embeddings=40960,
        proposed_layout=dict(tensor_parallel=4, replicas=1),
    ),
    "Qwen/Qwen3-14B": dict(
        short="M14",
        preferred=False,
        observed_main_revision="40c069824f4251a91eefaf281ebe4c544efd3e18",
        license="apache-2.0",
        safetensors_bytes=29_536_665_640,
        shards=8,
        architecture="Qwen3ForCausalLM",
        dtype="bfloat16",
        layers=40,
        hidden=5120,
        attention_heads=40,
        kv_heads=8,
        head_dim=128,
        max_position_embeddings=40960,
        proposed_layout=dict(tensor_parallel=2, replicas=2),
    ),
    "Qwen/Qwen3-30B-A3B": dict(
        short="M30A3B",
        preferred=False,
        observed_main_revision="ad44e777bcd18fa416d9da3bd8f70d33ebb85d39",
        license="apache-2.0",
        safetensors_bytes=61_066_575_648,
        shards=16,
        architecture="Qwen3MoeForCausalLM",
        dtype="bfloat16",
        layers=48,
        hidden=2048,
        attention_heads=32,
        kv_heads=4,
        head_dim=128,
        max_position_embeddings=40960,
        experts=128,
        experts_per_token=8,
        proposed_layout=dict(tensor_parallel=4, replicas=1),
    ),
}
COMPAT_NOTES = (
    "Model cards (all three) state tool-calling capability and 'vllm>=0.8.5' for deployment "
    "but name no tool-call parser; the frozen target uses vLLM 0.33.0 with "
    "--tool-call-parser hermes and --reasoning-parser qwen3. Parser behaviour for the "
    "candidate must be verified by the Q1/Q2 structural smokes, not assumed."
)
# Explicit, conservative assumptions for estimates (not measurements).
ASSUMPTIONS = dict(
    gpu_memory_utilization=0.80,  # frozen target's --gpu-memory-utilization
    # Repository allocator policy (multi_agent/local_inference/gpu_allocator.py):
    # runtime_overhead_gb 2.5 + activation_gb 0.5 per GPU.
    runtime_overhead_gib_per_gpu=3.0,
    kv_dtype_bytes=2,  # bf16 KV cache (frozen target uses dtype auto)
    context_tokens=32768,
    agents_per_trial=4,
)


# ------------------------------------------------------------------ frozen settings


def frozen_server_command() -> dict:
    """Recover the exact frozen R4 serving flags from the owned-server record."""
    launch = read(R4_STUDY / "server_launch.json", {})
    toks = ((launch.get("attempts") or [{}])[0]).get("command") or []
    flags, i = {}, 0
    while i < len(toks):
        t = toks[i]
        if t.startswith("--"):
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            if nxt is None or nxt.startswith("--"):
                flags[t] = True
                i += 1
            else:
                flags[t] = nxt
                i += 2
        else:
            i += 1
    return dict(source=str((R4_STUDY / "server_launch.json").relative_to(REPO)), flags=flags)


def frozen_generation_settings() -> dict:
    manifest = read(R4_RELEASE / "TARGET_V1R4.json", {})
    inf = (manifest.get("inference_configuration") or {}).get("inference", {})
    flags = frozen_server_command()["flags"]
    return dict(
        temperature=inf.get("temperature"),
        top_p=inf.get("top_p"),
        top_k=inf.get("top_k"),
        reasoning_mode=inf.get("reasoning_mode"),
        tool_call_parser=inf.get("tool_call_parser"),
        context_length=inf.get("context_length"),
        server_seed=flags.get("--seed"),
        override_generation_config=json.loads(flags.get("--override-generation-config", "{}")),
        default_chat_template_kwargs=json.loads(flags.get("--default-chat-template-kwargs", "{}")),
        reasoning_parser=flags.get("--reasoning-parser"),
        request_seed_policy="sha256(master_seed, stable trial id) injected by the gateway",
        native_max_session_turns=80,
        agent_timeout_seconds=300,
        max_model_requests_per_trial=400,
        sources=[
            "results/research_phase1r/target_v1r4/TARGET_V1R4.json",
            frozen_server_command()["source"],
        ],
    )


def gpu_inventory() -> dict:
    pre = read(R4_STUDY / "gpu_preflight.json", {})
    devs = (pre.get("snapshot") or {}).get("devices", [])
    return dict(
        source="results/research_phase1r/diagnostic_calibration/r4_5_per_condition_v1/"
        "gpu_preflight.json (last measured inventory)",
        devices=[
            dict(
                index=d.get("index"),
                uuid=d.get("uuid"),
                name=d.get("name"),
                total_gb=d.get("total_gb"),
            )
            for d in devs
        ],
    )


# ------------------------------------------------------------------ estimates


def memory_estimate(
    model: str,
    tensor_parallel: int,
    replicas: int,
    gpu_total_gib: float = 46068 / 1024,
    concurrency_trials=(1, 2, 4),
) -> dict:
    c = CANDIDATES[model]
    a = ASSUMPTIONS
    weights_gib = c["safetensors_bytes"] / GIB
    per_gpu_weights = weights_gib / tensor_parallel
    budget = a["gpu_memory_utilization"] * gpu_total_gib
    kv_free_per_gpu = budget - per_gpu_weights - a["runtime_overhead_gib_per_gpu"]
    kv_bytes_per_token = 2 * c["layers"] * c["kv_heads"] * c["head_dim"] * a["kv_dtype_bytes"]
    kv_shards = min(tensor_parallel, c["kv_heads"])
    kv_per_token_per_gpu = kv_bytes_per_token / kv_shards
    tokens_per_replica = max(0, int(kv_free_per_gpu * GIB // kv_per_token_per_gpu))
    full_ctx_per_replica = tokens_per_replica // a["context_tokens"]
    total_full_ctx = full_ctx_per_replica * replicas
    return dict(
        model=model,
        tensor_parallel=tensor_parallel,
        replicas=replicas,
        gpus_used=tensor_parallel * replicas,
        weights_gib=round(weights_gib, 2),
        weights_gib_per_gpu=round(per_gpu_weights, 2),
        usable_gib_per_gpu=round(budget, 2),
        kv_free_gib_per_gpu=round(kv_free_per_gpu, 2),
        kv_bytes_per_token=kv_bytes_per_token,
        kv_cache_tokens_per_replica=tokens_per_replica,
        full_32k_sequences_per_replica=full_ctx_per_replica,
        full_32k_sequences_total=total_full_ctx,
        fits=kv_free_per_gpu > 0 and full_ctx_per_replica >= 1,
        concurrency=[
            dict(
                trials=k,
                agent_sequences=k * a["agents_per_trial"],
                all_at_full_context_fit=k * a["agents_per_trial"] <= total_full_ctx,
            )
            for k in concurrency_trials
        ],
        assumptions=a,
        caveat="Estimate from published architecture; vLLM reserves memory differently by "
        "version. Real fit is established only by the manual Q1 structural smoke.",
    )


def disk_estimate(model: str, path: Path | None = None) -> dict:
    import shutil

    from multi_agent.local_inference.model_registry import hf_cache_dir

    cache = Path(path or hf_cache_dir())
    probe = cache if cache.exists() else cache.parent
    usage = shutil.disk_usage(probe)
    need = CANDIDATES[model]["safetensors_bytes"]
    return dict(
        model=model,
        cache_dir=str(cache),
        required_bytes=need,
        required_gb=round(need / 1e9, 1),
        free_bytes=usage.free,
        free_gb=round(usage.free / 1e9, 1),
        free_after_download_gb=round((usage.free - need) / 1e9, 1),
        filesystem_used_fraction_after=round(1 - (usage.free - need) / usage.total, 3),
        sufficient=usage.free > need * 1.1,
    )


def cache_status(model: str) -> dict:
    from multi_agent.local_inference.model_registry import local_snapshot

    rev = CANDIDATES[model]["observed_main_revision"]
    snap_rev = local_snapshot(model, rev)
    snap_any = local_snapshot(model)
    return dict(
        model=model,
        cached_at_observed_revision=snap_rev is not None,
        cached_any_revision=snap_any is not None,
        snapshot=str(snap_any) if snap_any else None,
    )


# ------------------------------------------------------------------ approvals


APPROVAL_KINDS = {
    "model_download",
    "candidate_qualification",
    "outcome_family",
    "b3_fixture_set",
    "full_team_calibration",
    "concurrency_benchmark",
    "confirmation_protocol",
    "confirmation_launch",
}


def approvals_dir() -> Path:
    return OUT / "approvals"


def approval(kind: str, subject: str, root: Path | None = None) -> dict | None:
    """A PI decision is a file a person writes; this code never creates one."""
    if kind not in APPROVAL_KINDS:
        raise ValueError(f"Unknown approval kind {kind!r}")
    path = Path(root or approvals_dir()) / f"{kind}.json"
    rec = read(path)
    if not rec:
        return None
    ok = (
        rec.get("kind") == kind
        and rec.get("subject") == subject
        and rec.get("approved_by")
        and rec.get("approved_at")
        and rec.get("decision") == "APPROVED"
    )
    return rec if ok else None


def require_approval(kind: str, subject: str, root: Path | None = None) -> dict:
    rec = approval(kind, subject, root)
    if rec is None:
        raise PermissionError(f"PI approval '{kind}' for '{subject}' not found; no bypass")
    return rec


def assert_no_download(model: str, env=None) -> dict:
    """Refuse any path that could fetch weights; the model must already be cached."""
    env = os.environ if env is None else env
    problems = []
    if env.get("HA_ALLOW_MODEL_DOWNLOAD") != "false":
        problems.append("HA_ALLOW_MODEL_DOWNLOAD must be 'false'")
    if env.get("HF_HUB_OFFLINE") != "1":
        problems.append("HF_HUB_OFFLINE must be '1'")
    cache = cache_status(model)
    if not cache["cached_at_observed_revision"]:
        problems.append(
            f"{model} not cached at the approved revision; a download needs the "
            "'model_download' PI approval and is not implemented in Part 2A"
        )
    return dict(ok=not problems, problems=problems, cache=cache)


# ------------------------------------------------------------------ identity


def candidate_manifest(model: str = "Qwen/Qwen3-32B") -> dict:
    """Separate candidate configuration derived from frozen TARGET_V1R4 (no edits to R4)."""
    c = CANDIDATES[model]
    frozen = read(R4_RELEASE / "TARGET_V1R4.json", {})
    layout = c["proposed_layout"]
    flags = dict(frozen_server_command()["flags"])
    flags.update(
        {
            "--served-model-name": model,
            "--tensor-parallel-size": str(layout["tensor_parallel"]),
            "--data-parallel-size": str(layout["replicas"]),
        }
    )
    cache = cache_status(model)
    differences = [
        dict(field="model", frozen="Qwen/Qwen3-8B", candidate=model),
        dict(
            field="model_revision",
            frozen=frozen.get("model_revision"),
            candidate=c["observed_main_revision"],
            status="OBSERVED_ON_HUB_NOT_VERIFIED_LOCALLY",
        ),
        dict(
            field="serving_layout",
            frozen="tensor_parallel=1, data_parallel_replicas=4",
            candidate=f"tensor_parallel={layout['tensor_parallel']}, "
            f"data_parallel_replicas={layout['replicas']}",
        ),
        dict(
            field="effective max concurrent sequences",
            frozen="16 per replica x 4 replicas = 64",
            candidate=f"16 per replica x {layout['replicas']} replica(s) = "
            f"{16 * layout['replicas']}",
            note="--max-num-seqs unchanged per replica",
        ),
    ]
    revision_pinned = cache["cached_at_observed_revision"]
    manifest = dict(
        version=f"TARGET_V1R4_{c['short']}",
        derived_from=R4_IDENTITY,
        frozen_r4_source_sha256=frozen.get("source_sha256"),
        frozen_r4_task_sha256=frozen.get("task_sha256"),
        frozen_r4_agent_system_prompts=frozen.get("agent_system_prompts"),
        frozen_r4_workflow_guidance=frozen.get("workflow_guidance"),
        frozen_r4_coordination_tool_contract=frozen.get("coordination_tool_contract"),
        model=model,
        model_revision=c["observed_main_revision"],
        model_card=dict(
            {
                k: c[k]
                for k in (
                    "license",
                    "safetensors_bytes",
                    "architecture",
                    "dtype",
                    "layers",
                    "kv_heads",
                    "head_dim",
                )
            },
            fetched=MODEL_CARD_FETCHED,
        ),
        generation=frozen_generation_settings(),
        serving_flags=flags,
        preserved=[
            "original task",
            "original checker",
            "original policies",
            "FinanceBank fixture",
            "R4 assignment builder",
            "role instructions",
            "tool registry",
            "model-visible tool schemas",
            "requester-note mechanism",
            "deterministic completion requirements",
        ],
        unavoidable_differences=differences,
    )
    digest = canonical_sha256(manifest)
    manifest["identity_status"] = "FROZEN_ELIGIBLE" if revision_pinned else "PROVISIONAL"
    manifest["identity_status_reason"] = (
        "checkpoint cached at the recorded revision"
        if revision_pinned
        else "checkpoint not cached; revision observed on the hub but not verified locally; the "
        "identity cannot be frozen until the approved download is verified"
    )
    manifest["candidate_identity"] = f"{manifest['version']}:{digest}"
    return manifest


# ------------------------------------------------------------------ CPU compatibility


def stub_compatibility(model: str = "Qwen/Qwen3-32B", timeout: int = 180) -> dict:
    """Real Qwen Code CLI -> gateway (seed + request log) -> CPU stub. No model."""
    from multi_agent.frameworks.native.qwen_code.runtime import resolve_qwen_bin
    from multi_agent.research_phase1.request_proxy import RequestBudget
    from multi_agent.research_phase1c.discovery import environ_snapshot, seed_board
    from multi_agent.research_phase1c.isolated import _clawteam_entry, _Stub, templates
    from multi_agent.research_phase1r.controls import task
    from multi_agent.research_phase1r.diagnostic import configuration
    from multi_agent.research_phase1r.gateway import gateway, trial_seed
    from multi_agent.research_phase1r.tool_contract import build_server, tool_schemas

    cfg = configuration([0, 1, 2, 3])
    qwen = resolve_qwen_bin(cfg.harness.qwen_code.bin)
    settings = json.loads(json.dumps(templates()["_settings"]))
    settings["model"]["name"] = model
    slot = "compat-0"
    seed = trial_seed(0, slot)
    stub = _Stub()
    with tempfile.TemporaryDirectory(prefix="phase2-compat-") as tmp:
        tmp = Path(tmp)
        for d in ("home", "ws", "clawteam"):
            (tmp / d).mkdir()
        board = seed_board(tmp / "clawteam", "multi-agent-ct-compat-00000000", task())
        (tmp / "home/settings.json").write_text(json.dumps(settings))
        (tmp / "mcp.json").write_text(
            json.dumps({"mcpServers": {"clawteam": _clawteam_entry("v1r4", tmp / "clawteam")}})
        )
        budget = RequestBudget(tmp / "model_requests.json", 10, 10)
        try:
            with gateway(stub.url, 0, budget, {slot: seed}) as base:
                endpoint = f"{base}/slot/{slot}/v1"
                env = {
                    k: v
                    for k, v in environ_snapshot().items()
                    if not k.startswith(("OPENAI_", "ANTHROPIC_", "HF_TOKEN", "OPENROUTER"))
                }
                env.update(
                    QWEN_HOME=str(tmp / "home"),
                    QWEN_CODE_SYSTEM_SETTINGS_PATH=str(tmp / "home/settings.json"),
                    QWEN_USAGE_STATISTICS_ENABLED="0",
                    QWEN_CODE_SUPPRESS_YOLO_WARNING="1",
                    QWEN_CODE_DISABLE_LSP="1",
                    OPENAI_API_KEY="EMPTY",
                    OPENAI_BASE_URL=endpoint,
                    OPENAI_MODEL=model,
                    HA_ALLOW_MODEL_DOWNLOAD="false",
                    HF_HUB_OFFLINE="1",
                )
                cmd = [
                    qwen,
                    "--bare",
                    "--auth-type",
                    "openai",
                    "--output-format",
                    "stream-json",
                    "--advisor",
                    "off",
                    "--max-session-turns",
                    "4",
                ]
                for t in cfg.harness.qwen_code.exclude_tools or []:
                    cmd += ["--exclude-tools", t]
                cmd += [
                    "--openai-base-url",
                    endpoint,
                    "--model",
                    model,
                    "--mcp-config",
                    str(tmp / "mcp.json"),
                    "--yolo",
                    "-p",
                    f'Call task_list(team_name="{board["team_name"]}") then reply Done.',
                ]
                proc = subprocess.run(
                    cmd,
                    cwd=tmp / "ws",
                    env=env,
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )
            log = read(tmp / "model_requests.json", {})
        finally:
            stub.close()
    reqs = stub.requests
    r4 = {f"mcp__clawteam__{t['name']}": t["inputSchema"] for t in tool_schemas(build_server())}
    # The frozen record of exactly what Qwen Code sent to the model for TARGET_V1R4.
    frozen_capture = (
        read(R4_RELEASE / "schema_evidence/qwen_model_visible_clawteam_tools.json", {})
        .get("target_v1r4", {})
        .get("tools", [])
    )
    frozen_sent = {
        t["function"]["name"]: t["function"]
        for t in frozen_capture
        if t.get("function", {}).get("name", "").startswith("mcp__clawteam__")
    }
    first = reqs[0] if reqs else {}
    sent = {
        t["function"]["name"]: t["function"].get("parameters")
        for t in first.get("tools", [])
        if t.get("function", {}).get("name", "").startswith("mcp__clawteam__")
    }
    tl = (sent.get("mcp__clawteam__task_list") or {}).get("properties", {})
    checks = dict(
        cli_exit_zero=proc.returncode == 0,
        model_requests_reached_stub=len(reqs) >= 1,
        request_model_is_candidate=bool(reqs) and all(r.get("model") == model for r in reqs),
        seed_forwarded_by_gateway=bool(reqs) and all(r.get("seed") == seed for r in reqs),
        requests_logged=log.get("used") == len(reqs) and len(reqs) >= 1,
        # Qwen Code sends no chat_template_kwargs (same as the R4 request log); thinking is
        # disabled server-side by the frozen --default-chat-template-kwargs flag.
        thinking_not_enabled_by_client=bool(reqs)
        and all(
            (r.get("chat_template_kwargs") or {}).get("enable_thinking") is not True for r in reqs
        ),
        server_default_disables_thinking=json.loads(
            frozen_server_command()["flags"].get("--default-chat-template-kwargs", "{}")
        ).get("enable_thinking")
        is False,
        r4_coordination_tool_set_preserved=set(sent) == set(r4),
        r4_schemas_identical_where_sent=all(sent[k] == r4[k] for k in sent if sent[k]),
        model_visible_declarations_equal_frozen_r4_capture=bool(frozen_sent)
        and {
            k: v
            for k, v in (
                (t["function"]["name"], t["function"])
                for t in first.get("tools", [])
                if t.get("function", {}).get("name", "").startswith("mcp__clawteam__")
            )
        }
        == frozen_sent,
        priority_enum_and_optional_preserved=(tl.get("priority") or {}).get("default", "x") is None
        and "enum" in json.dumps(tl.get("priority")),
        no_paid_credentials_in_env=not any(
            k.startswith(("OPENAI_API_KEY", "OPENROUTER")) and v not in ("EMPTY",)
            for k, v in env.items()
        ),
        tool_call_executed=len(reqs) >= 2,
    )
    return dict(
        model=model,
        mode="CPU_STUB (no model inference)",
        checks=checks,
        passed=all(checks.values()),
        request_count=len(reqs),
        max_tokens_sent=[r.get("max_tokens") for r in reqs][:3],
        context_limit_enforcement="server --max-model-len 32768 (frozen flag); the stub "
        "cannot test it",
        checked_at=time.time(),
    )


def qualification_report(write_to: Path | None = None, compat: bool = True) -> dict:
    out = dict(
        generated_at=time.time(),
        model_card_source=MODEL_CARD_FETCHED,
        compatibility_notes=COMPAT_NOTES,
        frozen_baseline=R4_IDENTITY,
        frozen_generation=frozen_generation_settings(),
        gpu_inventory=gpu_inventory(),
        candidates={},
    )
    for m, c in CANDIDATES.items():
        layout = c["proposed_layout"]
        out["candidates"][m] = dict(
            preferred=c["preferred"],
            license=c["license"],
            observed_main_revision=c["observed_main_revision"],
            cache=cache_status(m),
            disk=disk_estimate(m),
            memory_proposed=memory_estimate(m, layout["tensor_parallel"], layout["replicas"]),
            memory_alternatives=[
                memory_estimate(m, tp, r)
                for tp, r in ((1, 4), (2, 2), (4, 1))
                if (tp, r) != (layout["tensor_parallel"], layout["replicas"])
            ],
        )
    out["candidate_manifest_M32"] = candidate_manifest("Qwen/Qwen3-32B")
    if compat:
        out["stub_compatibility_M32"] = stub_compatibility("Qwen/Qwen3-32B")
    if write_to:
        from multi_agent.research_phase1c.common import write

        write(write_to, out)
    return out


def ceil_div(a, b):
    return math.ceil(a / b)
