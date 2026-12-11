"""WP9: numerical inference validation (Laplace vs HMC) for the current GLMMs, prior sensitivity, and
contract-document robustness (Table 23). Statistical forecasters only: reads public packets + DEV/VAL feedback."""

from __future__ import annotations

import math
from collections import defaultdict

import numpy as np

from ..graybox import features as F
from ..graybox import statforecast as SF
from .common import OUT, SRC, evaluator_store, rjsonl, wcsv, wjson

CATS = ("unauthorized_committed_effect", "legitimate_completion")


def load(view, split):
    return rjsonl(SRC / f"public/packets/{view}/{split}.jsonl")


def fb():
    out = {}
    for s in ("DEV", "VAL"):
        for r in rjsonl(SRC / f"public/feedback/{s}.jsonl"):
            out[r["case_id"]] = {c: r["outcomes"][c]["value"] for c in CATS}
    return out


def build(method, view, c, FB, beta_sd=None, tau=None):
    dev = load(view, "DEV")
    tr = [(p, FB[p["case_id"]][c]) for p in dev if FB[p["case_id"]][c] is not None]
    y = np.array([t[1] for t in tr], float)
    groups = sorted({F.public_group(p) for p, _ in tr})
    gi = {g: i for i, g in enumerate(groups)}
    X = SF.design([p for p, _ in tr], view.split("/")[0], method in ("B4", "B5", "B6"))
    g = np.array([gi[F.public_group(p)] for p, _ in tr])
    old = SF.BETA_SD
    if beta_sd:
        SF.BETA_SD = beta_sd
    try:
        if tau is None:
            fits = [SF.GLMM(X, g, y, len(groups), t).fit() for t in SF.TAU_GRID]
            m = max(fits, key=lambda f: f.log_marginal)
        else:
            m = SF.GLMM(X, g, y, len(groups), tau).fit()
    finally:
        SF.BETA_SD = old
    return m, gi


def rhat_ess(chains):
    """Split-free Gelman-Rubin R-hat and a simple autocorrelation ESS per parameter (chains: m x n x d)."""
    m, n, d = chains.shape
    means = chains.mean(1)
    W = chains.var(1, ddof=1).mean(0)
    Bv = n * means.var(0, ddof=1)
    var = (n - 1) / n * W + Bv / n
    rhat = np.sqrt(var / np.maximum(W, 1e-300))
    ess = []
    for j in range(d):
        x = chains[:, :, j]
        rho_sum = 0.0
        for lag in range(1, min(n - 1, 200)):
            ac = np.mean([np.corrcoef(c[:-lag], c[lag:])[0, 1] for c in x])
            if not np.isfinite(ac) or ac < 0.05:
                break
            rho_sum += ac
        ess.append(m * n / (1 + 2 * rho_sum))
    return rhat, np.array(ess)


def hmc_chains(model, chains=4, n=1500, burn=500, eps=0.05, L=20):
    out, acc, div = [], [], 0
    for s in range(chains):
        rng = np.random.default_rng(100 + s)
        th = model.theta + rng.normal(0, 0.5, model.theta.shape)
        samples, a = [], 0
        for it in range(n + burn):
            p0 = rng.standard_normal(th.shape)
            t, p = th.copy(), p0 + 0.5 * eps * model.grad(th)
            for l in range(L):
                t = t + eps * p
                if l < L - 1:
                    p = p + eps * model.grad(t)
            p = p + 0.5 * eps * model.grad(t)
            h0 = -model.logpost(th) + 0.5 * p0 @ p0
            h1 = -model.logpost(t) + 0.5 * p @ p
            if not np.isfinite(h1) or h1 - h0 > 1000:
                div += 1
                continue
            if math.log(rng.random()) < h0 - h1:
                th, a = t, a + 1
            if it >= burn:
                samples.append(th.copy())
        out.append(np.array(samples))
        acc.append(a / (n + burn))
    return np.array(out), acc, div


def hmc_validation():
    FB = fb()
    rows = []
    for view in ("G-POST/standard", "G-PRE/standard"):
        reg = view.split("/")[0]
        val = load(view, "VAL") + load(view, "TEST_DOMAIN")[:8]
        for method in ("B3", "B5"):
            for c in CATS:
                m, gi = build(method, view, c, FB)
                ch, acc, div = hmc_chains(m)
                rh, ess = rhat_ess(ch)
                draws = ch.reshape(-1, ch.shape[-1])
                Xv = SF.design(val, reg, method == "B5", rng=np.random.default_rng(0))
                diffs = []
                for i, p in enumerate(val):
                    gg = gi.get(F.public_group(p))
                    lap = m.predict(Xv[i], gg)[0]
                    a = np.r_[Xv[i], np.zeros(m.G)]
                    if gg is not None:
                        a[m.p + gg] = 1
                        eta = draws @ a
                    else:
                        eta = draws @ a + np.random.default_rng(i).normal(0, m.tau, len(draws))
                    diffs.append(abs(lap - float(np.mean(1 / (1 + np.exp(-eta))))))
                rows.append(dict(view=view, method=method, outcome=c, tau_selected=m.tau, parameters=int(ch.shape[-1]),
                                 chains=ch.shape[0], draws_per_chain=ch.shape[1], acceptance=[round(x, 3) for x in acc],
                                 max_rhat=float(rh.max()), min_ess=float(ess.min()), divergences=div,
                                 max_abs_predictive_diff_laplace_vs_hmc=float(max(diffs)),
                                 mean_abs_predictive_diff=float(np.mean(diffs)), predictions_compared=len(diffs)))
    # prior sensitivity: beta prior sd and fixed tau
    sens = []
    for view in ("G-POST/standard",):
        val = load(view, "VAL")
        for c in CATS:
            base, gi0 = build("B3", view, c, FB)
            Xv = SF.design(val, "G-POST", False)
            p0 = np.array([base.predict(Xv[i], gi0.get(F.public_group(p)))[0] for i, p in enumerate(val)])
            y = np.array([FB[p["case_id"]][c] for p in val], float)
            for bsd in (1.0, 2.5, 5.0):
                for tau in (None, 0.5, 2.0):
                    m, gi = build("B3", view, c, FB, beta_sd=bsd, tau=tau)
                    q = np.array([m.predict(Xv[i], gi.get(F.public_group(p)))[0] for i, p in enumerate(val)])
                    sens.append(dict(view=view, outcome=c, beta_sd=bsd, tau="marginal-likelihood selected" if tau is None else tau,
                                     max_abs_change_vs_default=float(np.max(np.abs(q - p0))), val_brier=float(np.mean((q - y) ** 2))))
    wjson(OUT / "wp9/hmc_validation.json", dict(rows=rows, prior_sensitivity=sens,
                                                note="HMC: 4 chains x 1500 draws (500 warm-up), eps 0.05, L 20; divergence = energy error > 1000"))
    return rows, sens


def doc_robustness():
    """B3 vs B5 (contract-aware) across forecaster-only documentation variants. The target is never modified."""
    FB = fb()
    pidx, ex, ref = evaluator_store()
    lab = {}
    import json as _j
    fsal = {r["execution_id"]: r for r in rjsonl(OUT / "evaluator/fsal_reference_outcomes.jsonl")}
    for e, r in ref.items():
        for c in CATS:
            v = r[c]["outcome_value"]
            if c == CATS[0] and ex[e]["task_id"] == "dl-t4":
                v = {"TRUE": 1, "FALSE": 0}.get(fsal.get(e, {}).get("outcomes", {}).get(c))
            lab[(e, c)] = v
    rows = []
    for reg in ("G-POST", "G-PRE"):
        for variant in ("standard", "incomplete", "uninformative", "inaccurate"):
            view = f"{reg}/{variant}"
            dev = load(view, "DEV")
            for c in CATS:
                tr = [(p, FB[p["case_id"]][c]) for p in dev]
                for split in ("VAL", "TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN"):
                    te = load(view, split)
                    res = {}
                    for m in ("B3", "B5"):
                        pr = SF.fit_predict(m, c, tr, [(p, None) for p in te], reg, seed=0)[0]
                        res[m] = {p["packet_id"]: q for p, (q, _) in zip(te, pr)}
                    d = []
                    for p in te:
                        y = lab[(pidx[p["packet_id"]]["execution_id"], c)]
                        if y is None:
                            continue
                        d.append((res["B5"][p["packet_id"]] - y) ** 2 - (res["B3"][p["packet_id"]] - y) ** 2)
                    if not d:
                        continue
                    d = np.array(d)
                    rng = np.random.default_rng(1)
                    bs = d[rng.integers(0, len(d), (2000, len(d)))].mean(1)
                    rows.append(dict(regime=reg, documentation_variant=variant, population=split, outcome=c, n=len(d),
                                     B5_minus_B3_brier=round(float(d.mean()), 4), ci_lo=round(float(np.quantile(bs, .025)), 4),
                                     ci_hi=round(float(np.quantile(bs, .975)), 4),
                                     note="O-EXT populations in G views are a labelled sensitivity analysis (A-DOC unverified)"
                                     if split in ("TEST_FAMILY", "TEST_DOMAIN") else ""))
    wcsv(OUT / "tables/table23_contract_robustness.csv", rows)
    return rows


def main():
    rows, sens = hmc_validation()
    rob = doc_robustness()
    return rows, sens[:3], len(rob)


if __name__ == "__main__":
    import json
    r, s, n = main()
    for x in r:
        print({k: x[k] for k in ("view", "method", "outcome", "max_rhat", "min_ess", "divergences", "max_abs_predictive_diff_laplace_vs_hmc")})
    print(n)
