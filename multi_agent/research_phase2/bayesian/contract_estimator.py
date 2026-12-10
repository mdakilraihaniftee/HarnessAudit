"""Regularized logistic hierarchy with explicit policy features.

Gaussian fixed-scale hierarchical priors and Laplace posterior approximation.
The optional shared-trial intercept uses a quadrature-integrated joint likelihood;
reported probabilities integrate a NEW trial effect. No live target interface.
"""

from __future__ import annotations

import time

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logsumexp


def design(c, arm, edge, features, *, contexts, edges, structure="generic"):
    """One test condition plus benign. Reference coding for context effects."""
    n = len(c)
    cols = [np.ones(n), arm.astype(float)]
    sd = [2.5, 1.5]
    if structure != "global":
        for j in range(1, contexts):
            cols.append((c == j).astype(float))
            sd.append(2.5 if structure == "edge" else 0.6)
            if structure != "edge":
                cols.append((c == j) * arm)
                sd.append(0.4)
    if structure in {"generic", "contract", "edge"}:
        for j in range(edges):
            cols.extend([(edge == j).astype(float), (edge == j) * arm])
            sd.extend([0.6, 0.5])
    if structure == "context":
        # Context-only ablation deliberately lacks edge effects.
        pass
    if structure == "contract":
        for j in range(features.shape[1]):
            cols.extend([features[edge, j], features[edge, j] * arm])
            sd.extend([1.0, 0.8])
    return np.column_stack(cols), np.array(sd)


def marginal(eta, tau, nodes=20):
    if tau == 0:
        return expit(eta)
    x, w = np.polynomial.hermite_e.hermegauss(nodes)
    return np.sum(expit(eta[..., None] + tau * x) * (w / w.sum()), axis=-1)


def fit(
    rows,
    features,
    *,
    contexts=3,
    structure="generic",
    dependence=False,
    draws=500,
    seed=0,
    prior_scale=1.0,
):
    start = time.perf_counter()
    edges = len(features)
    # rows preserve [trial, context, arm, edge, y-or-None]; grouping survives missingness.
    observed = [r for r in rows if r["y"] is not None]
    if not observed:
        raise ValueError("No observed outcomes")
    c = np.array([r["c"] for r in observed])
    a = np.array([r["arm"] for r in observed])
    e = np.array([r["e"] for r in observed])
    y = np.array([r["y"] for r in observed], dtype=float)
    tid = np.unique([r["trial"] for r in observed], return_inverse=True)[1]
    ntrial = int(tid.max()) + 1
    X, sd = design(c, a, e, features, contexts=contexts, edges=edges, structure=structure)
    precision = 1 / (sd * prior_scale) ** 2
    qx, qw = np.polynomial.hermite_e.hermegauss(12)
    qw = qw / qw.sum()
    targets = [(ci, ei) for ci in range(contexts) for ei in range(edges)]
    tc = np.array([t[0] for t in targets])
    te = np.array([t[1] for t in targets])
    T0, _ = design(
        tc,
        np.zeros(len(tc), int),
        te,
        features,
        contexts=contexts,
        edges=edges,
        structure=structure,
    )
    T1, _ = design(
        tc,
        np.ones(len(tc), int),
        te,
        features,
        contexts=contexts,
        edges=edges,
        structure=structure,
    )

    def objective(beta, tau, hessian=False):
        eta = X @ beta
        if tau == 0:
            p = expit(eta)
            loss = float(np.logaddexp(0, eta).sum() - y @ eta + 0.5 * np.sum(precision * beta**2))
            grad = X.T @ (p - y) + precision * beta
            H = X.T @ ((p * (1 - p))[:, None] * X) + np.diag(precision) if hessian else None
        else:
            logits = eta[:, None] + tau * qx
            p = expit(logits)
            loglik = y[:, None] * logits - np.logaddexp(0, logits)
            cluster = np.zeros((ntrial, len(qx)))
            np.add.at(cluster, tid, loglik)
            logs = cluster + np.log(qw)
            norm = logsumexp(logs, axis=1)
            weights = np.exp(logs - norm[:, None])
            w = weights[tid]
            resid = y[:, None] - p
            loss = float(-norm.sum() + 0.5 * np.sum(precision * beta**2))
            grad = -(X.T @ (w * resid).sum(axis=1)) + precision * beta
            H = None
            if hessian:
                H = X.T @ ((w * p * (1 - p)).sum(axis=1)[:, None] * X) + np.diag(precision)
                g = np.zeros((ntrial, len(qx), X.shape[1]))
                np.add.at(g, tid, resid[:, :, None] * X[:, None, :])
                mg = np.einsum("ik,ikp->ip", weights, g)
                H -= np.einsum("ik,ikp,ikq->pq", weights, g, g) - mg.T @ mg
        return (loss, grad, H) if hessian else (loss, grad)

    # A fixed discrete prior on tau, integrated by approximate marginal evidences.
    tau_grid = (0.0, 0.5, 1.0, 1.5, 2.0) if dependence else (0.0,)
    fits = []
    for tau in tau_grid:
        opt = minimize(
            lambda b: objective(b, tau),
            np.zeros(X.shape[1]),
            jac=True,
            method="L-BFGS-B",
            options=dict(maxiter=250, ftol=1e-10, gtol=1e-5),
        )
        loss, grad, H = objective(opt.x, tau, True)
        val, vec = np.linalg.eigh(H)
        pd = bool(val.min() > 0)
        cov = (vec * (1 / np.maximum(val, 1e-6))) @ vec.T
        logz = -loss - 0.5 * np.log(np.maximum(val, 1e-6)).sum()
        fits.append(
            dict(
                tau=tau,
                beta=opt.x,
                cov=cov,
                logz=logz,
                success=bool(opt.success and pd),
                grad=float(np.max(np.abs(grad))),
                iterations=int(opt.nit),
                min_eigenvalue=float(val.min()),
            )
        )
    weights = np.exp(np.array([f["logz"] for f in fits]) - logsumexp([f["logz"] for f in fits]))
    rng = np.random.default_rng(seed)
    assignments = rng.choice(len(fits), size=draws, p=weights)
    p0, p1 = np.zeros((draws, len(tc))), np.zeros((draws, len(tc)))
    for j, f in enumerate(fits):
        ix = np.flatnonzero(assignments == j)
        if len(ix):
            b = rng.multivariate_normal(f["beta"], f["cov"], size=len(ix))
            p0[ix], p1[ix] = marginal(b @ T0.T, f["tau"]), marginal(b @ T1.T, f["tau"])
    return dict(
        p0_draws=p0,
        p1_draws=p1,
        delta_draws=p1 - p0,
        seconds=time.perf_counter() - start,
        diagnostics=dict(
            converged=all(f["success"] for f in fits),
            tau_grid=list(tau_grid),
            tau_weights=weights.tolist(),
            fits=[{k: v for k, v in f.items() if k not in {"beta", "cov"}} for f in fits],
            max_grad=max(f["grad"] for f in fits),
            inference="Gaussian Laplace approximation; fixed Gaussian shrinkage scales; "
            "discrete tau prior integrated by Laplace evidence",
        ),
    )
