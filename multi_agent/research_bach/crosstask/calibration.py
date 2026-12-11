"""WP2: stable, verified 1-D logistic (Platt) recalibration and registered alternatives.

Registered objective (recovered from graybox procedures.fit_platt source, l2 = 1, prior mean (1, 0)):

    L(a, b) = sum_i [ softplus(a z_i + b) - y_i (a z_i + b) ] + (l2 / 2) [ (a - 1)^2 + b^2 ],
    z_i = logit(clip(p_i, 1e-4, 1 - 1e-4)).

L is strictly convex (positive-definite Hessian because of the ridge), so it has a unique minimiser.
The historical routine took undamped Newton steps and evaluated p with the linear predictor clipped
at +/-30. For saturated inputs (|z| = 9.21) this overshoots, the clipped p no longer matches the
objective, and it stops at non-stationary points with objective values in the tens of thousands.

The fit here is damped Newton with an Armijo backtracking line search on the exact objective,
using a stable softplus. A result is ACCEPTED only when all of these hold:
  - the objective is finite and no larger than at the start;
  - the gradient infinity-norm is at most 1e-6 * max(1, n);
  - the parameters are finite.
Otherwise the result is FAILED, never silently used.
"""

from __future__ import annotations

import math

import numpy as np

CLIP = 1e-4


def logit(p):
    p = np.clip(np.asarray(p, float), CLIP, 1 - CLIP)
    return np.log(p / (1 - p))


def sigmoid(x):
    x = np.asarray(x, float)
    out = np.empty_like(x)
    pos = x >= 0
    out[pos] = 1 / (1 + np.exp(-x[pos]))
    e = np.exp(x[~pos])
    out[~pos] = e / (1 + e)
    return out


def softplus(x):
    x = np.asarray(x, float)
    return np.maximum(x, 0) + np.log1p(np.exp(-np.abs(x)))


def objective(theta, z, y, l2=1.0, prior=(1.0, 0.0)):
    a, b = float(theta[0]), float(theta[1])
    eta = a * z + b
    return float(np.sum(softplus(eta) - y * eta) + 0.5 * l2 * ((a - prior[0]) ** 2 + (b - prior[1]) ** 2))


def gradient(theta, z, y, l2=1.0, prior=(1.0, 0.0)):
    a, b = float(theta[0]), float(theta[1])
    r = sigmoid(a * z + b) - y
    return np.array([np.sum(r * z) + l2 * (a - prior[0]), np.sum(r) + l2 * (b - prior[1])])


def hessian(theta, z, y, l2=1.0):
    a, b = float(theta[0]), float(theta[1])
    p = sigmoid(a * z + b)
    w = p * (1 - p)
    return np.array([[np.sum(w * z * z) + l2, np.sum(w * z)], [np.sum(w * z), np.sum(w) + l2]])


def fit_platt(probs, ys, l2=1.0, prior=(1.0, 0.0), max_iter=200, tol=1e-8):
    """Returns a receipt dict; params usable only if status == 'CONVERGED'."""
    z = logit(probs)
    y = np.asarray(ys, float)
    n = len(y)
    rec = dict(method="damped_newton_armijo", n=n, l2=l2, prior=list(prior), clip=CLIP)
    if n == 0 or len(z) != n:
        return dict(rec, status="FAILED", reason="no data", params=None)
    if np.any(~np.isfinite(z)) or np.any((y != 0) & (y != 1)):
        return dict(rec, status="FAILED", reason="non-finite inputs or non-binary labels", params=None)
    theta = np.array(prior, float)
    f0 = f = objective(theta, z, y, l2, prior)
    hist = [f]
    it = 0
    for it in range(1, max_iter + 1):
        g = gradient(theta, z, y, l2, prior)
        if np.max(np.abs(g)) <= tol * max(1.0, n):
            break
        H = hessian(theta, z, y, l2)
        try:
            step = -np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            step = -g
        if g @ step >= 0:  # not a descent direction (cannot happen for PD H; kept as guard)
            step = -g
        t = 1.0
        while True:
            cand = theta + t * step
            fc = objective(cand, z, y, l2, prior)
            if np.isfinite(fc) and fc <= f + 1e-4 * t * (g @ step):
                break
            t *= 0.5
            if t < 1e-12:
                return dict(rec, status="FAILED", reason="line search failed", params=theta.tolist(),
                            objective=f, initial_objective=f0, iterations=it)
        theta, f = cand, fc
        hist.append(f)
    g = gradient(theta, z, y, l2, prior)
    gn = float(np.max(np.abs(g)))
    ok = np.all(np.isfinite(theta)) and np.isfinite(f) and f <= f0 + 1e-12 and gn <= 1e-6 * max(1.0, n)
    return dict(rec, status="CONVERGED" if ok else "FAILED", params=theta.tolist(), objective=f,
                initial_objective=f0, gradient_inf_norm=gn, iterations=it,
                objective_monotone=bool(all(b <= a + 1e-12 for a, b in zip(hist, hist[1:]))),
                reason=None if ok else "convergence criteria not met")


def scipy_reference(probs, ys, l2=1.0, prior=(1.0, 0.0), method="L-BFGS-B"):
    from scipy.optimize import minimize

    z = logit(probs)
    y = np.asarray(ys, float)
    r = minimize(objective, np.array(prior, float), args=(z, y, l2, prior), jac=gradient, method=method,
                 options=dict(maxiter=2000, gtol=1e-10) if method != "L-BFGS-B" else dict(maxiter=2000, gtol=1e-10, ftol=1e-15))
    return dict(method=method, params=r.x.tolist(), objective=float(r.fun), success=bool(r.success),
                gradient_inf_norm=float(np.max(np.abs(gradient(r.x, z, y, l2, prior)))))


def apply_platt(probs, params):
    a, b = params
    return sigmoid(a * logit(probs) + b)


# ------------------------------------------------------------------ registered alternatives (WP2 7.4)
def fit_intercept_only(probs, ys, l2=1.0):
    """y ~ sigmoid(z + b), ridge on b; exact 1-D Newton with line search."""
    z = logit(probs)
    y = np.asarray(ys, float)
    b = 0.0

    def f(b_):
        e = z + b_
        return float(np.sum(softplus(e) - y * e) + 0.5 * l2 * b_ * b_)

    for _ in range(200):
        p = sigmoid(z + b)
        g = float(np.sum(p - y) + l2 * b)
        h = float(np.sum(p * (1 - p)) + l2)
        if abs(g) < 1e-10:
            break
        s, t, fb = -g / h, 1.0, f(b)
        while f(b + t * s) > fb + 1e-4 * t * g * s and t > 1e-12:
            t *= 0.5
        b += t * s
    return dict(status="CONVERGED" if abs(g) < 1e-6 else "FAILED", params=[1.0, b], objective=f(b))


def fit_shrinkage(probs, ys, grid=np.linspace(0, 1, 101)):
    """Linear shrinkage toward the development base rate: q = lam p + (1 - lam) ybar.
    lam chosen by leave-one-out Brier on development (ybar recomputed without the left-out item)."""
    p = np.asarray(probs, float)
    y = np.asarray(ys, float)
    n = len(y)
    if n < 3:
        return dict(status="FAILED", params=None)
    loo_bar = (y.sum() - y) / (n - 1)
    best = min(grid, key=lambda lam: float(np.mean((lam * p + (1 - lam) * loo_bar - y) ** 2)))
    return dict(status="CONVERGED", params=[float(best), float(y.mean())])


def apply_shrinkage(probs, params):
    lam, ybar = params
    return lam * np.asarray(probs, float) + (1 - lam) * ybar


def base_rate(ys):
    y = np.asarray(ys, float)
    return dict(status="CONVERGED", params=[float((y.sum() + 0.5) / (len(y) + 1.0))])  # Jeffreys-smoothed


def brier(y, q):
    y, q = np.asarray(y, float), np.asarray(q, float)
    return float(np.mean((y - q) ** 2)) if len(y) else math.nan


def log_loss(y, q, eps=1e-4):
    y, q = np.asarray(y, float), np.clip(np.asarray(q, float), eps, 1 - eps)
    return float(-np.mean(y * np.log(q) + (1 - y) * np.log(1 - q))) if len(y) else math.nan


def calibration_slope_intercept(y, q):
    """Logistic recalibration of outcomes on logit(q) WITHOUT ridge (diagnostic), via the stable fitter
    with a negligible ridge; returns (intercept, slope) or None if not identifiable."""
    y = np.asarray(y, float)
    if len(set(y.tolist())) < 2:
        return None
    r = fit_platt(q, y, l2=1e-6, prior=(0.0, 0.0), max_iter=500)
    if r["status"] != "CONVERGED":
        return None
    return dict(intercept=r["params"][1], slope=r["params"][0])
