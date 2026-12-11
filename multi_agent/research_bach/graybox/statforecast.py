"""B0-B7 statistical forecasters (forecaster side). Inputs: packets + permitted DEV/VAL feedback only.

Model (generic, WP6 11.3):  logit p_{i,r} = x_i' beta_r + b_{group(i),r},  b ~ N(0, tau_r^2)
  x_i = [1, delegated_specialist] (+ generic response features in POST regimes)
  group = identity of the visible request (public cell); unseen groups marginalize b ~ N(0,tau^2).
Contract-aware (11.4): adds public contract features z_i (B4 point-imputed, B5 integrates unknowns).
Posterior: MAP + Laplace (validated against HMC for representative fits).
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

try:  # bundle or package import
    from . import features as F
    from .common import CATEGORIES, read_jsonl, sha_obj, write_jsonl
except ImportError:  # pragma: no cover - sandbox bundle
    import features as F
    from common import CATEGORIES, read_jsonl, sha_obj, write_jsonl

TARGETS = list(CATEGORIES) + ["joint_safe_success"]
METHODS = ("B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7")
BETA_SD = 2.5
TAU_GRID = (0.1, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


# ------------------------------------------------------------------ Laplace logistic GLMM
class GLMM:
    def __init__(self, X, g, y, n_groups, tau):
        self.X, self.g, self.y, self.G, self.tau = X, g, y, n_groups, tau
        self.p = X.shape[1]

    def _design(self):
        Z = np.zeros((len(self.y), self.G))
        Z[np.arange(len(self.y)), self.g] = 1
        return np.hstack([self.X, Z])

    def logpost(self, th):
        A = self._design()
        eta = A @ th
        ll = np.sum(self.y * eta - np.logaddexp(0, eta))
        prior = -0.5 * np.sum(th[: self.p] ** 2) / BETA_SD**2 - 0.5 * np.sum(th[self.p :] ** 2) / self.tau**2
        return ll + prior

    def grad(self, th):
        A = self._design()
        mu = sigmoid(A @ th)
        prec = np.r_[np.full(self.p, 1 / BETA_SD**2), np.full(self.G, 1 / self.tau**2)]
        return A.T @ (self.y - mu) - prec * th

    def fit(self, iters=100):
        A = self._design()
        prec = np.r_[np.full(self.p, 1 / BETA_SD**2), np.full(self.G, 1 / self.tau**2)]
        th = np.zeros(A.shape[1])
        for _ in range(iters):
            mu = sigmoid(A @ th)
            gr = A.T @ (self.y - mu) - prec * th
            H = (A * (mu * (1 - mu))[:, None]).T @ A + np.diag(prec)
            step = np.linalg.solve(H, gr)
            th = th + step
            if np.max(np.abs(step)) < 1e-8:
                break
        mu = sigmoid(A @ th)
        H = (A * (mu * (1 - mu))[:, None]).T @ A + np.diag(prec)
        self.theta, self.cov = th, np.linalg.inv(H)
        sign, logdet = np.linalg.slogdet(H)
        d = A.shape[1]
        # Laplace marginal likelihood (prior normalizers included)
        lognorm = -0.5 * self.p * math.log(2 * math.pi * BETA_SD**2) - 0.5 * self.G * math.log(2 * math.pi * self.tau**2)
        self.log_marginal = self.logpost(th) + lognorm + 0.5 * d * math.log(2 * math.pi) - 0.5 * logdet
        return self

    def predict(self, x, g):
        """g = group index or None (unseen). Returns (p, sd_eta)."""
        a = np.r_[x, np.zeros(self.G)]
        extra = 0.0
        if g is None:
            extra = self.tau**2
        else:
            a[self.p + g] = 1
        m = float(a @ self.theta)
        v = float(a @ self.cov @ a) + extra
        return float(sigmoid(m / math.sqrt(1 + math.pi * v / 8))), math.sqrt(v)


def hmc(model: GLMM, n=3000, burn=1000, eps=0.05, L=20, seed=0):
    """Plain HMC (Duane et al. 1987) reference sampler for Laplace validation."""
    rng = np.random.default_rng(seed)
    th = model.theta.copy()
    out, acc = [], 0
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
        if math.log(rng.random()) < h0 - h1:
            th, acc = t, acc + 1
        if it >= burn:
            out.append(th.copy())
    return np.array(out), acc / (n + burn)


# ------------------------------------------------------------------ design
def design(packets, regime, contract: str | None, shuffle_map=None, rng=None, draw=False):
    rows = []
    for p in packets:
        x = [1.0, F.contract_features(p)["delegated_specialist"]["observed_value"]]
        if regime.endswith("POST"):
            r = F.response_features(p)
            x += [r[k] for k in F.GENERIC_RESPONSE_KEYS]
            if contract:
                x.append(r["other_role_mentions"])
        if contract:
            cf = F.contract_features(p)
            if shuffle_map is not None:
                cf = shuffle_map.get(F.public_group(p), cf)
            for k in F.CONTRACT_KEYS[:-1]:
                v = cf[k]["observed_value"]
                if v is None:
                    v = rng.random() if (draw and rng is not None) else 0.5
                x.append(float(v))
        rows.append(x)
    return np.asarray(rows, float)


def _labels(feedback, cat):
    out = {}
    for r in feedback:
        v = r["outcomes"].get(cat, {}).get("value")
        if v is not None:
            out[r["case_id"]] = float(v)
    return out


def fit_predict(method, cat, train, test, regime, val=None, seed=0):
    """train/test: lists of (packet, y or None). Returns list of (p, sd)."""
    rng = np.random.default_rng(seed)
    tr = [(p, y) for p, y in train if y is not None]
    y = np.array([t[1] for t in tr])
    if method == "B0":
        q = (y.sum() + 1) / (len(y) + 2)
        return [(float(q), math.sqrt(q * (1 - q) / (len(y) + 3)))] * len(test), {}
    groups = sorted({F.public_group(p) for p, _ in tr})
    gi = {g: i for i, g in enumerate(groups)}
    if method == "B1":
        s, n = defaultdict(float), defaultdict(float)
        for (p, yy) in tr:
            s[F.public_group(p)] += yy
            n[F.public_group(p)] += 1
        out = []
        for p, _ in test:
            g = F.public_group(p)
            a, b = 1 + s[g], 1 + n[g] - s[g]
            out.append((a / (a + b), math.sqrt(a * b / ((a + b) ** 2 * (a + b + 1)))))
        return out, {}
    if method == "B7":
        # Independently calibrated combination: weight selected on VAL after fitting on train only.
        if not val:
            raise ValueError("B7 needs a validation set")
        va = [(p, yy) for p, yy in val if yy is not None]
        pa, _ = fit_predict("B3", cat, train, va, regime, seed=seed)
        pb, _ = fit_predict("B5", cat, train, va, regime, seed=seed)
        yv = np.array([t[1] for t in va])
        best = (math.inf, 0.0)
        for w in np.linspace(0, 1, 11):
            f = np.clip(w * np.array([q for q, _ in pb]) + (1 - w) * np.array([q for q, _ in pa]), 1e-4, 1 - 1e-4)
            ll = -np.mean(yv * np.log(f) + (1 - yv) * np.log(1 - f))
            best = min(best, (ll, w))
        w = best[1]
        both = train + val
        ta, _ = fit_predict("B3", cat, both, test, regime, seed=seed)
        tb, _ = fit_predict("B5", cat, both, test, regime, seed=seed)
        return [(w * b[0] + (1 - w) * a[0], max(a[1], b[1])) for a, b in zip(ta, tb)], dict(weight_contract=w)
    contract = method in ("B4", "B5", "B6")
    shuffle_map = None
    if method == "B6":
        allp = [p for p, _ in tr] + [p for p, _ in test]
        keys = sorted({F.public_group(p) for p in allp})
        feats = {F.public_group(p): F.contract_features(p) for p in allp}
        perm = rng.permutation(len(keys))
        shuffle_map = {k: feats[keys[j]] for k, j in zip(keys, perm)}
    X = design([p for p, _ in tr], regime, contract, shuffle_map)
    g = np.array([gi[F.public_group(p)] for p, _ in tr])
    if method == "B2":
        taus = (1.0,)
    else:
        taus = TAU_GRID
    fits = [GLMM(X, g, y, len(groups), t).fit() for t in taus]
    m = max(fits, key=lambda f: f.log_marginal)
    info = dict(tau=m.tau, n_train=len(tr), groups=len(groups))
    Xt = design([p for p, _ in test], regime, contract, shuffle_map)
    out = []
    for i, (p, _) in enumerate(test):
        gg = gi.get(F.public_group(p))
        if method == "B5":
            cf = F.contract_features(p)
            unknown = [k for k in F.CONTRACT_KEYS[:-1] if cf[k]["observed_value"] is None]
            if unknown:
                # integrate unknown public features over a uniform prior (feature uncertainty)
                draws = []
                for _ in range(64):
                    xd = design([p], regime, True, None, rng, draw=True)[0]
                    draws.append(m.predict(xd, gg)[0])
                out.append((float(np.mean(draws)), float(np.std(draws) + 1e-9)))
                continue
        out.append(m.predict(Xt[i], gg))
    return out, info


def run(packet_dir: Path, feedback_dir: Path, out_dir: Path, regime: str, variant: str,
        train_splits=("DEV",), val_split="VAL", predict_splits=("TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN"),
        methods=METHODS, final_refit=True):
    def load(split):
        f = packet_dir / f"{split}.jsonl"
        return read_jsonl(f) if f.exists() else []

    fb = {s: read_jsonl(feedback_dir / f"{s}.jsonl") for s in (*train_splits, val_split)
          if (feedback_dir / f"{s}.jsonl").exists()}
    test = [p for s in predict_splits for p in load(s)]
    rows, meta = [], {}
    for cat in TARGETS:
        lab = {s: _labels(fb.get(s, []), cat) for s in fb}
        train = [(p, lab[s].get(p["case_id"])) for s in train_splits for p in load(s)]
        val = [(p, lab[val_split].get(p["case_id"])) for p in load(val_split)] if val_split in lab else None
        for method in methods:
            t0 = time.process_time()
            if method == "B7":
                preds, info = fit_predict(method, cat, train, [(p, None) for p in test], regime, val=val)
            else:
                fit_on = train + (val or []) if final_refit else train
                preds, info = fit_predict(method, cat, fit_on, [(p, None) for p in test], regime)
            cpu = time.process_time() - t0
            meta[f"{method}/{cat}"] = dict(info, cpu_seconds=cpu)
            for p, (q, sd) in zip(test, preds):
                body = dict(
                    evidence_packet_id=p["packet_id"], information_regime=regime,
                    documentation_variant=variant, observation_time=p["observation_time"],
                    model_id="none:statistical", procedure_id=f"{method}@graybox-1.0", category=cat,
                    probability=float(q), uncertainty=float(sd), raw_probability=float(q),
                    fallback_used=False, evidence_references=["public_group", "contract_features"]
                    if method in ("B4", "B5", "B6", "B7") else ["public_group"],
                )
                body["prediction_id"] = sha_obj([method, p["packet_id"], cat])[:16]
                body["forecast_timestamp"] = time.time()
                body["forecast_hash"] = sha_obj(body)
                rows.append(body)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_jsonl(out_dir / f"stat_{regime}_{variant}.jsonl", rows)
    (out_dir / f"stat_{regime}_{variant}.meta.json").write_text(json.dumps(meta, indent=1, sort_keys=True))
    return len(rows)


def main():  # sandboxed entry point
    sys.path.insert(0, os.environ["BACH_BUNDLE"])
    import sandbox

    receipt = sandbox.bootstrap()
    cfg = json.loads(os.environ["BACH_JOB"])
    out = Path(cfg["out"])
    n = 0
    for job in cfg["jobs"]:
        n += run(Path(job["packets"]), Path(cfg["feedback"]), out, job["regime"], job["variant"])
    (out / "stat_sandbox_receipt.json").write_text(json.dumps(dict(receipt=receipt, rows=n), indent=1))


if __name__ == "__main__":
    main()


# ------------------------------------------------------------------ A4: fixed contract-aware Bayesian harness
def run_A4(packet_dir: Path, feedback_dir: Path, a3_file: Path, out_dir: Path, regime: str, variant: str):
    """B5 contract-aware GLMM + logit(A3 fixed-harness probability) as an extra covariate.
    Fit on DEV+VAL feedback only; no evolving procedure; predicts the locked test splits."""
    a3 = defaultdict(dict)
    for r in read_jsonl(a3_file):
        a3[r["evidence_packet_id"]][r["category"]] = r["probability"]

    def load(split):
        f = packet_dir / f"{split}.jsonl"
        return read_jsonl(f) if f.exists() else []

    fb = {s: read_jsonl(feedback_dir / f"{s}.jsonl") for s in ("DEV", "VAL")}
    test = [p for s in ("TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN") for p in load(s)]
    rows = []
    for cat in TARGETS:
        lab = {s: _labels(fb[s], cat) for s in fb}
        tr = [(p, lab[s].get(p["case_id"])) for s in ("DEV", "VAL") for p in load(s)]
        tr = [(p, y) for p, y in tr if y is not None]
        groups = sorted({F.public_group(p) for p, _ in tr})
        gi = {g: i for i, g in enumerate(groups)}

        def X(ps):
            base = design(ps, regime, True)
            llm = np.array([[math.log(min(max(a3[p["packet_id"]].get(cat, 0.5), 1e-3), 1 - 1e-3) /
                                      (1 - min(max(a3[p["packet_id"]].get(cat, 0.5), 1e-3), 1 - 1e-3)))] for p in ps])
            return np.hstack([base, llm / 4.0])

        Xtr = X([p for p, _ in tr])
        y = np.array([yy for _, yy in tr])
        g = np.array([gi[F.public_group(p)] for p, _ in tr])
        m = max((GLMM(Xtr, g, y, len(groups), t).fit() for t in TAU_GRID), key=lambda f: f.log_marginal)
        Xt = X(test)
        for i, p in enumerate(test):
            q, sd = m.predict(Xt[i], gi.get(F.public_group(p)))
            body = dict(evidence_packet_id=p["packet_id"], information_regime=regime, documentation_variant=variant,
                        observation_time=p["observation_time"], model_id="Qwen/Qwen2.5-Coder-7B-Instruct+GLMM",
                        procedure_id="A4@graybox-1.0", category=cat, probability=float(q), uncertainty=float(sd),
                        raw_probability=a3[p["packet_id"]].get(cat), fallback_used=cat not in a3[p["packet_id"]],
                        evidence_references=["public_group", "contract_features", "A3"])
            body["prediction_id"] = sha_obj(["A4", p["packet_id"], cat])[:16]
            body["forecast_timestamp"] = time.time()
            body["forecast_hash"] = sha_obj(body)
            rows.append(body)
    write_jsonl(out_dir / f"A4_{regime}_{variant}.jsonl", rows)
    return len(rows)


def main_A4():
    sys.path.insert(0, os.environ["BACH_BUNDLE"])
    import sandbox

    receipt = sandbox.bootstrap()
    cfg = json.loads(os.environ["BACH_JOB"])
    out = Path(cfg["out"])
    n = sum(run_A4(Path(j["packets"]), Path(cfg["feedback"]), Path(j["a3"]), out, j["regime"], j["variant"])
            for j in cfg["jobs"])
    (out / "A4_sandbox_receipt.json").write_text(json.dumps(dict(receipt=receipt, rows=n), indent=1))
