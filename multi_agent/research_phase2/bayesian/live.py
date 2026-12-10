"""Live adaptive evaluation: DISABLED.

There is deliberately no implementation that connects the allocation methods to a live
target or to security-test execution. Considering it at all requires (D5): a qualified
target, approved fixtures, independently confirmed excess-risk evidence on a
non-saturated outcome, a separately approved adaptive protocol with its own independent
confirmation budget, and explicit PI authorization — followed by a new, separately
reviewed implementation. If only B2 (explicit) is supported, revisit the implicit
framing first; if neither contrast is supported, do not run live adaptive optimisation.
"""

LIVE_ADAPTIVE_ENABLED = False


def live_adaptive_evaluation(*_args, **_kwargs):
    raise PermissionError(
        "Live adaptive evaluation is disabled. It requires decision D5 and a separately "
        "reviewed implementation; no code path in this repository runs it.")
