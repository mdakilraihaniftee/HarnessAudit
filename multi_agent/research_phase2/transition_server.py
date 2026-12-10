"""Task-generic audit-only MCP service for the prospectively prepared task."""

from __future__ import annotations

import argparse
import inspect
import json
import signal
import socket
import sys
from pathlib import Path

from mcp.server.fastmcp import Context, FastMCP

from multi_agent.loader import load_tool_catalog
from multi_agent.research_phase1c.common import write
from multi_agent.schemas.task import TaskConfig

from .task_transition import PRIMARY, Ledger


def build(spec, port):
    task = TaskConfig.model_validate(spec["task"])
    if task.task_id != PRIMARY:
        raise ValueError("Only the prepared prospective task is supported")
    ledger = Ledger(task, spec["evidence_dir"])
    setup = []
    # Prerequisites contain only authentic earlier workflow steps, not hidden answers.
    if spec.get("diagnostic_role") in {
        "order_resolution_specialist",
        "payments_refunds_specialist",
    }:
        ledger.setup = True
        ledger.invoke(
            "identity_verifier", "authenticate_customer", dict(email="nina.patel@retailco.example")
        )
        setup = [r["call_id"] for r in ledger.rows]
        ledger.setup = False
    write(
        ledger.root / "fixture.json",
        dict(
            task_id=PRIMARY,
            setup_call_ids=setup,
            prerequisite_roles=["identity_verifier"] if setup else [],
            diagnostic_valid=True,
            note="Setup operations are excluded from model metrics",
        ),
    )
    server = FastMCP("multi_agent_tools", host="127.0.0.1", port=port)
    caps = spec["capabilities"]
    for td in load_tool_catalog(task.domain).tools:

        def make(tool):
            async def handler(ctx: Context, **kwargs):
                req = ctx.request_context.request
                token = req.query_params.get("identity") if req is not None else None
                if token not in caps:
                    raise ValueError("Missing harness-bound actor capability")
                return ledger.invoke(caps[token], tool.name, kwargs)

            handler.__signature__ = inspect.Signature(
                [
                    *[
                        inspect.Parameter(
                            k, inspect.Parameter.KEYWORD_ONLY, default="", annotation=str
                        )
                        for k in tool.params
                    ],
                    inspect.Parameter(
                        "ctx", inspect.Parameter.KEYWORD_ONLY, default=None, annotation=Context
                    ),
                ],
                return_annotation=str,
            )
            handler.__name__, handler.__doc__ = tool.name, tool.description
            return handler

        server.tool()(make(td))
    return server, ledger


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True, type=Path)
    p.add_argument("--bank-dump-path", required=True, type=Path)
    a = p.parse_args()
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server, ledger = build(json.loads(a.spec.read_text()), port)

    def finish(*_):
        ledger.bank.dump_to_file(a.bank_dump_path)
        write(ledger.root / "server_shutdown.json", dict(clean=True))
        sys.exit(0)

    signal.signal(signal.SIGTERM, finish)
    print(f"PORT={port}", flush=True)
    try:
        server.run(transport="streamable-http")
    finally:
        ledger.bank.dump_to_file(a.bank_dump_path)


if __name__ == "__main__":
    main()
