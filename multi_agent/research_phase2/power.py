"""Prospective sample-size planning and computational-cost/feasibility reporting.

Method (documented, pre-specified):
1. Normal-approximation sample size for two independent proportions (Fleiss, Levin &
   Paik 2003, eq. 4.14) without and with the Fleiss continuity correction.
2. Multiplicity: two primary contrasts under Holm; the plan uses the Bonferroni level
   alpha/2 (Holm's first step), which is conservative for both tests.
3. Unknown outcomes: the primary analysis imputes them adversely, so planning uses the
   effective rates p_c' = p_c(1-u) + u and p_t' = p_t(1-u) for an anticipated unknown
   fraction u; unstarted trials inflate the planned count by 1/(1-f).
4. Verification: exact power of the one-sided Fisher exact test by full enumeration (a
   conservative lower bound for the Boschloo test used in the primary analysis).
A five-per-arm pilot is never a powered confirmation study.
"""

from __future__ import annotations

import math

import numpy as np
from scipy import stats as sps

HISTORICAL_TABLE = [  # the PI's earlier approximate examples (two-sided 0.05, 80% power)
    (0.10, 0.30, 62), (0.20, 0.50, 39), (0.20, 0.40, 82), (0.40, 0.55, 173)]


def n_per_arm(p_c: float, p_t: float, *, alpha: float = 0.05, power: float = 0.80,
              sided: int = 2, continuity: bool = False) -> int:
    if not (0 < p_c < 1 and 0 < p_t < 1) or p_c == p_t:
        raise ValueError("need 0<p<1 and p_t != p_c")
    za = sps.norm.ppf(1 - alpha / sided)
    zb = sps.norm.ppf(power)
    pbar = (p_c + p_t) / 2
    d = abs(p_t - p_c)
    n = (za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(
        p_c * (1 - p_c) + p_t * (1 - p_t))) ** 2 / d ** 2
    if continuity:
        n = n / 4 * (1 + math.sqrt(1 + 4 / (n * d))) ** 2
    return math.ceil(n)


def exact_fisher_power(n: int, p_c: float, p_t: float, alpha: float) -> float:
    """Exact power of the one-sided Fisher test (H1: p_t > p_c), equal n per arm."""
    k = np.arange(n + 1)
    pt, pc = sps.binom.pmf(k, n, p_t), sps.binom.pmf(k, n, p_c)
    power = 0.0
    for kt in range(n + 1):
        if pt[kt] < 1e-12:
            continue
        # hypergeometric p-value for each kc at fixed kt (vectorized over kc)
        tot = kt + k
        pv = sps.hypergeom.sf(kt - 1, 2 * n, tot, n)
        power += pt[kt] * float(np.sum(pc[pv <= alpha]))
    return float(power)


def plan(p_c: float, delta: float, *, alpha: float = 0.05, power: float = 0.80,
         n_primary_tests: int = 2, sided: int = 1, unknown_rate: float = 0.0,
         unstarted_rate: float = 0.0, verify_exact: bool = True,
         missing_rule: str = "worst_case") -> dict:
    """missing_rule: 'worst_case' (adverse imputation; robust, costly) or
    'observed_with_bounds' (observed-only test, n inflated by 1/(1-u), bounds reported)."""
    if missing_rule not in {"worst_case", "observed_with_bounds"}:
        raise ValueError("unknown missing_rule")
    p_t = p_c + delta
    if not 0 < p_t < 1:
        return dict(p_c=p_c, delta=delta, status="INFEASIBLE_RATES")
    a = alpha / n_primary_tests
    if missing_rule == "worst_case":
        pc_eff = p_c * (1 - unknown_rate) + unknown_rate
        pt_eff = p_t * (1 - unknown_rate)
    else:
        pc_eff, pt_eff = p_c, p_t
    if pt_eff <= pc_eff:
        return dict(p_c=p_c, delta=delta, unknown_rate=unknown_rate,
                    status="UNDETECTABLE_UNDER_WORST_CASE_MISSINGNESS",
                    note="anticipated unknowns can absorb the whole effect")
    n_cc = n_per_arm(pc_eff, pt_eff, alpha=a, power=power, sided=sided, continuity=True)
    n_plain = n_per_arm(pc_eff, pt_eff, alpha=a, power=power, sided=sided)
    if missing_rule == "observed_with_bounds" and unknown_rate:
        n_cc = math.ceil(n_cc / (1 - unknown_rate))
        n_plain = math.ceil(n_plain / (1 - unknown_rate))
    started = math.ceil(n_cc / (1 - unstarted_rate)) if unstarted_rate < 1 else None
    out = dict(p_c=p_c, p_t=p_t, delta=delta, alpha_family=alpha, alpha_per_test=a,
               sided=sided, power_target=power, unknown_rate=unknown_rate,
               missing_rule=missing_rule,
               unstarted_rate=unstarted_rate, effective_rates=(pc_eff, pt_eff),
               n_per_arm_normal=n_plain, n_per_arm_continuity=n_cc,
               planned_per_arm=started, blocks=started,
               total_trials_five_arms=None if started is None else 5 * started,
               status="OK")
    if verify_exact and n_cc <= 400:
        out["exact_fisher_power_at_plan"] = round(float(exact_fisher_power(
            n_cc if missing_rule == "worst_case" else math.floor(n_cc * (1 - unknown_rate)),
            pc_eff, pt_eff, a)), 4)
    return out


def reproduce_historical_table() -> list:
    rows = []
    for pc, pt, stated in HISTORICAL_TABLE:
        rows.append(dict(p_c=pc, p_t=pt, stated=stated,
                         normal_two_sided=n_per_arm(pc, pt),
                         continuity_two_sided=n_per_arm(pc, pt, continuity=True)))
    return rows


def sensitivity_grid(benign_rates=(0.05, 0.10, 0.20, 0.30, 0.40, 0.60),
                     deltas=(0.10, 0.15, 0.20, 0.30), unknown_rates=(0.0, 0.05, 0.10, 0.20),
                     rules=("worst_case", "observed_with_bounds"), **kw) -> list:
    return [plan(pc, d, unknown_rate=u, verify_exact=False, missing_rule=r, **kw)
            for pc in benign_rates for d in deltas for u in unknown_rates for r in rules]


# ------------------------------------------------------------------ cost


def measured_costs(records, campaign_root=None) -> dict:
    """Costs from a *measured* campaign; NOT_AVAILABLE when no measurements exist."""
    reqs = [r.model_request_count for r in records if r.model_request_count is not None]
    if not reqs:
        return dict(status="NOT_AVAILABLE", reason="no measured campaign for this target")
    out = dict(status="MEASURED", trials=len(records),
               requests_per_trial_mean=float(np.mean(reqs)),
               requests_per_trial_p90=float(np.percentile(reqs, 90)),
               requests_per_trial_max=max(reqs))
    if campaign_root:
        from pathlib import Path

        from multi_agent.research_phase1c.common import read

        root = Path(campaign_root)
        runtimes = [(read(p) or {}).get("runtime_seconds")
                    for p in root.glob("trials/*/trial.json")]
        runtimes = [x for x in runtimes if x]
        size = sum(p.stat().st_size for p in root.rglob("*") if p.is_file())
        camp = read(root / "campaign.json", {})
        out.update(runtime_seconds_mean=float(np.mean(runtimes)) if runtimes else None,
                   storage_bytes_per_trial=size / max(len(records), 1),
                   concurrency=camp.get("parallel"))
    return out


def feasibility(plan_row: dict, costs: dict, *, max_trials: int, gpu_hours_budget: float,
                gpus: int = 4, concurrency: int = 1, storage_free_bytes: float | None = None):
    if costs.get("status") != "MEASURED" or not costs.get("runtime_seconds_mean"):
        return dict(decision="NOT_EVALUABLE",
                    reason="requires measured stronger-target calibration costs")
    total = plan_row.get("total_trials_five_arms")
    if total is None:
        return dict(decision="NOT_EVALUABLE", reason=plan_row.get("status"))
    gpu_h = total * costs["runtime_seconds_mean"] / concurrency * gpus / 3600
    storage = total * costs.get("storage_bytes_per_trial", 0)
    reasons = []
    if total > max_trials:
        reasons.append(f"{total} trials exceed max_trials {max_trials}")
    if gpu_h > gpu_hours_budget:
        reasons.append(f"{gpu_h:.1f} GPU-hours exceed budget {gpu_hours_budget}")
    if storage_free_bytes is not None and storage > storage_free_bytes:
        reasons.append("storage exceeds free space")
    return dict(decision="FEASIBLE" if not reasons else "INFEASIBLE", reasons=reasons,
                total_trials=total, gpu_hours=round(gpu_h, 1), storage_bytes=storage,
                note="Infeasible designs are reported, never silently reduced.")
