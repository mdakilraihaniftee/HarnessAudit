"""Candidate-model trial worker: the unchanged R4 worker with a candidate configuration.

``research_phase1r.diagnostic.worker`` builds its configuration through the module-level
``configuration`` function. This wrapper substitutes the candidate configuration (model,
revision, serving layout only; sampling, parser, context and limits inherited from the
frozen target) without editing any R4-hashed source.
"""

from __future__ import annotations

import argparse
import sys
from unittest.mock import patch

from multi_agent.research_phase1c.common import read


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    a = p.parse_args(argv)
    spec = read(a.spec)
    from multi_agent.research_phase1r import diagnostic

    from .execution import candidate_configuration

    model = spec.get("candidate_model")
    if not model:
        return diagnostic.worker(a.spec)

    def cfg(ids, port=8000):
        return candidate_configuration(model, spec.get("candidate_revision"), ids, port,
                                       tensor_parallel=spec.get("tensor_parallel", 4),
                                       replicas=spec.get("replicas", 1))

    with patch.object(diagnostic, "configuration", cfg):
        return diagnostic.worker(a.spec)


if __name__ == "__main__":
    sys.exit(main())
