"""ec-t1-only message capture around the unchanged historical loopback gateway.

The gateway's JSON parser sees the actual incoming body. A module-local JSON
facade records messages against that thread's reserved request, leaving forwarding,
seed injection, budgets and the historical gateway source untouched. Headers and
credentials are never captured. One gateway per campaign process is required.
"""

from __future__ import annotations

import contextlib
import json
import threading
from unittest.mock import patch

from multi_agent.research_phase1c.common import write
from multi_agent.research_phase1r import gateway as original


@contextlib.contextmanager
def gateway(endpoint, port, budget, seeds):
    local = threading.local()
    reserve = budget.reserve

    def capture_reservation(slot):
        row = reserve(slot)
        local.row = row
        return row

    class JsonCapture:
        dumps = staticmethod(json.dumps)

        @staticmethod
        def loads(data):
            body = json.loads(data)
            row = getattr(local, "row", None)
            if (
                row is not None
                and isinstance(body, dict)
                and isinstance(body.get("messages"), list)
            ):
                path = budget.path.parent / "request_context" / f"{row['id']}.json"
                write(
                    path, dict(request_id=row["id"], slot=row["trial"], messages=body["messages"])
                )
                path.chmod(0o600)
            return body

    with (
        patch.object(budget, "reserve", capture_reservation),
        patch.object(original, "json", JsonCapture),
        original.gateway(endpoint, port, budget, seeds) as base,
    ):
        yield base
