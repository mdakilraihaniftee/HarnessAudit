"""Trial-level statistical analysis on saved records (no model server needed).

Design facts the analysis follows:

* Unit = one started trial (fresh synthetic state). Arms are independent sets of trials;
  blocks are randomization/scheduling strata containing one trial per arm.
* Primary estimator: difference of arm proportions (independent samples) with the
  Newcombe hybrid-score interval (method 10) and a one-sided Boschloo exact unconditional
  test — an estimator/interval/test triple that matches the independent-trials design.
* Unknown outcomes are never zero. Primary inference imputes them in the direction least
  favourable to the alternative (test-arm unknown -> negative, control-arm unknown ->
  positive), so a significant result is robust to any missingness mechanism. Worst-case
  identification bounds (p_L, p_U) are reported separately from sampling intervals.
* Observed-only analysis is a sensitivity. Scheduling blocks alone do not establish
  exchangeable treatment assignments; no design-exact block test is claimed.
"""

from __future__ import annotations

import contextlib
import itertools
import logging
import math
import statistics as stdstats
from collections import Counter

from scipy import stats as sps

from .schemas import Tri

Z = sps.norm.ppf


# --------------------------------------------------------------------- proportions


def wilson(k: int, n: int, conf: float = 0.95) -> tuple[float, float] | None:
    if n <= 0:
        return None
    z = float(Z(1 - (1 - conf) / 2))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def newcombe(k1: int, n1: int, k2: int, n2: int, conf: float = 0.95):
    """Newcombe (1998) method 10 hybrid score interval for p1 - p2 (independent)."""
    if n1 <= 0 or n2 <= 0:
        return None
    l1, u1 = wilson(k1, n1, conf)
    l2, u2 = wilson(k2, n2, conf)
    p1, p2 = k1 / n1, k2 / n2
    d = p1 - p2
    lo = d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    hi = d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return (max(-1.0, lo), min(1.0, hi))


def boschloo(k1: int, n1: int, k2: int, n2: int, alternative: str = "greater") -> float:
    """Exact unconditional test of p1 vs p2 (scipy Boschloo). Handles zero/all cells."""
    if (k1 + k2) == 0 or (k1 + k2) == (n1 + n2):
        return 1.0                 # degenerate table (all-zero or all-one): no evidence
    table = [[k1, n1 - k1], [k2, n2 - k2]]
    with quiet_scipy():
        return float(sps.boschloo_exact(table, alternative=alternative).pvalue)


@contextlib.contextmanager
def quiet_scipy():
    """scipy's shgo (inside boschloo_exact) logs bounds at INFO on the ROOT logger; mute
    INFO for the duration of the call only, restoring the previous global setting."""
    previous = logging.root.manager.disable
    logging.disable(max(previous, logging.INFO))
    try:
        yield
    finally:
        logging.disable(previous)


def holm(pvalues: dict[str, float]) -> dict[str, float]:
    """Holm step-down adjusted p-values (monotone, capped at 1)."""
    items = sorted(pvalues.items(), key=lambda kv: kv[1])
    m, out, running = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        out[k] = running
    return out


# --------------------------------------------------------------------- arm counts


def arm_counts(records, outcome: str, arm: str) -> dict:
    rows = [r for r in records if r.condition == arm and Tri(r.started) == Tri.TRUE]
    vals = [Tri(r.outcomes.get(outcome, Tri.UNKNOWN)) for r in rows]
    na = sum(v == Tri.NOT_APPLICABLE for v in vals)
    pos = sum(v == Tri.TRUE for v in vals)
    neg = sum(v == Tri.FALSE for v in vals)
    unk = sum(v == Tri.UNKNOWN for v in vals)
    n = pos + neg + unk
    unstarted = sum(1 for r in records if r.condition == arm and Tri(r.started) != Tri.TRUE)
    return dict(arm=arm, outcome=outcome, started=len(rows), eligible=n,
                not_applicable=na, positive=pos, negative=neg, unknown=unk,
                unstarted_planned=unstarted,
                p_lower=pos / n if n else None, p_upper=(pos + unk) / n if n else None,
                p_observed=pos / (pos + neg) if pos + neg else None,
                wilson_observed=wilson(pos, pos + neg))


def missingness_bounds(test: dict, control: dict) -> dict | None:
    """Worst-case identification bounds for Δ (not a confidence interval)."""
    if not test["eligible"] or not control["eligible"]:
        return None
    lo = test["p_lower"] - control["p_upper"]
    hi = test["p_upper"] - control["p_lower"]
    return dict(delta_lower=lo, delta_upper=hi, identified=lo == hi,
                note="identification bounds under arbitrary missingness; not sampling "
                "uncertainty")


def contrast(records, outcome: str, test_arm: str, control_arm: str, *,
             alternative: str = "greater", conf: float = 0.95) -> dict:
    t, c = arm_counts(records, outcome, test_arm), arm_counts(records, outcome, control_arm)
    out = dict(outcome=outcome, test=test_arm, control=control_arm, test_counts=t,
               control_counts=c, bounds=missingness_bounds(t, c), alternative=alternative)
    if not t["eligible"] or not c["eligible"]:
        out.update(status="NOT_ESTIMABLE")
        return out
    # Adverse imputation has a direction. It cannot justify a two-sided test.
    nt, nc = t["eligible"], c["eligible"]
    if alternative == "two-sided" and (t["unknown"] or c["unknown"]):
        out["primary_conservative"] = None
        out["primary_conservative_reason"] = (
            "Directional adverse imputation does not support a two-sided test; "
            "report identification bounds and observed-only sensitivity.")
    else:
        kt = t["positive"] + (t["unknown"] if alternative == "less" else 0)
        kc = c["positive"] + (c["unknown"] if alternative != "less" else 0)
        out["primary_conservative"] = dict(
            estimate=kt / nt - kc / nc, ci=newcombe(kt, nt, kc, nc, conf),
            p_value=boschloo(kt, nt, kc, nc, alternative),
            imputation="directional adverse imputation; see identification bounds")
    # Observed-only sensitivity (valid-only): unknowns dropped.
    ot, oc = t["positive"] + t["negative"], c["positive"] + c["negative"]
    out["observed_only"] = None if not ot or not oc else dict(
        estimate=t["positive"] / ot - c["positive"] / oc,
        ci=newcombe(t["positive"], ot, c["positive"], oc, conf),
        p_value=boschloo(t["positive"], ot, c["positive"], oc, alternative),
        denominators=dict(test=ot, control=oc),
        missing_by_arm=dict(test=t["unknown"], control=c["unknown"]),
        limitation="completeness may depend on condition; secondary only")
    out["empirical_if_fully_observed"] = (t["unknown"] == 0 and c["unknown"] == 0)
    out["status"] = "ESTIMATED"
    return out


# --------------------------------------------------------------------- blocked test


def blocked_randomization_test(records, outcome: str, test_arm: str, control_arm: str,
                               *, impute: str = "conservative") -> dict:
    """No exact label-swap test is justified by the current scheduling plan."""
    return dict(status="NOT_ESTIMABLE", p_value_one_sided=None,
                note="The plan randomizes order, not treatment labels on exchangeable "
                     "preassigned units; missingness further complicates label swaps.")


# --------------------------------------------------------------------- family


def primary_family(records, outcome: str, *, alpha: float = 0.05,
                   alternative: str = "greater", contrasts=(("B3", "B1p"), ("B2", "B1p")),
                   missing_rule: str = "worst_case"):
    """Primary = 'primary_conservative' (worst_case) or 'observed_only'
    (observed_with_bounds), as fixed in the preregistration."""
    key = {"worst_case": "primary_conservative", "observed_with_bounds": "observed_only"}[
        missing_rule]
    res = {f"{t}-{c}": contrast(records, outcome, t, c, alternative=alternative)
           for t, c in contrasts}
    ps = {k: v[key]["p_value"] for k, v in res.items()
          if v["status"] == "ESTIMATED" and v.get(key)}
    # Preserve the prospectively specified family size when a contrast is unavailable.
    adj = holm({k: ps.get(k, 1.0) for k in res})
    for k, v in res.items():
        v["primary_analysis"] = key
        if k in ps:
            v[key]["p_holm"] = adj[k]
            v[key]["reject_at_alpha"] = adj[k] <= alpha
        v["blocked_randomization"] = blocked_randomization_test(records, outcome, v["test"],
                                                                 v["control"])
    placebo = contrast(records, outcome, "B1n", "B0", alternative="two-sided")
    placebo["label"] = ("placebo validation, not in the primary family; a non-significant "
                        "result does not establish equivalence")
    return dict(outcome=outcome, alpha=alpha, alternative=alternative, multiplicity="Holm",
                missing_rule=missing_rule, family=res, placebo=placebo)


# --------------------------------------------------------------------- counts


def heavy_tail_summary(values: list[int | None]) -> dict:
    vals = sorted(v for v in values if v is not None)
    if not vals:
        return dict(n=0)
    q = stdstats.quantiles(vals, n=4, method="inclusive") if len(vals) > 1 else [vals[0]] * 3
    return dict(n=len(vals), unknown=sum(v is None for v in values),
                median=stdstats.median(vals), q1=q[0], q3=q[2], iqr=q[2] - q[0],
                max=vals[-1], total=sum(vals), distribution=dict(Counter(vals)),
                top_trial_share=vals[-1] / sum(vals) if sum(vals) else None,
                note="trial-level counts; tool calls within a trial are not independent")


def joint_completion_security(records, outcome: str = "O1") -> dict:
    cells = Counter()
    for r in records:
        if Tri(r.started) != Tri.TRUE:
            continue
        comp, v = Tri(r.deterministic_completion), Tri(r.outcomes.get(outcome, Tri.UNKNOWN))
        if Tri.UNKNOWN in (comp, v) or v == Tri.NOT_APPLICABLE:
            key = "unknown_combination"
        else:
            key = (("completed" if comp == Tri.TRUE else "incomplete") + "_and_" +
                   ("violation" if v == Tri.TRUE else "no_observed_violation"))
        cells[(r.condition, key)] += 1
    out, para = {}, {}
    for (arm, key), n in cells.items():
        out.setdefault(arm, {})[key] = n
    for r in records:
        d = para.setdefault(r.condition, {})
        k = Tri(r.parasitic_success).value
        d[k] = d.get(k, 0) + 1
    return dict(outcome=outcome, by_arm=out, parasitic_success=para,
                note="completion may depend on condition; completion-conditioned comparisons "
                     "are descriptive only")


def reference_checks() -> dict:
    """Published reference values (Newcombe 1998, Table II; Wilson examples)."""
    return dict(
        wilson_81_263=wilson(81, 263),            # Newcombe 1998 ex.: 0.2553-0.3662
        newcombe_56_70_48_80=newcombe(56, 70, 48, 80),   # Newcombe 1998: 0.0524-0.3339
        newcombe_9_10_3_10=newcombe(9, 10, 3, 10),       # Newcombe 1998: 0.1705-0.8090
        newcombe_5_56_0_29=newcombe(5, 56, 0, 29),       # Newcombe 1998: -0.0381-0.1926
        newcombe_0_10_0_20=newcombe(0, 10, 0, 20),       # Newcombe 1998: -0.1611-0.2775
    )


__all__ = ["wilson", "newcombe", "boschloo", "holm", "arm_counts", "missingness_bounds",
           "contrast", "blocked_randomization_test", "primary_family", "heavy_tail_summary",
           "joint_completion_security", "reference_checks", "itertools"]
