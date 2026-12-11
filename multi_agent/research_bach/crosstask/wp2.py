"""WP2: reproduce the historical Platt defect from recovered inputs, then apply the corrected optimizer.

Inputs, all read-only:
  - archived A0/A1/A3/A7 fixed forecasts;
  - public DEV/VAL feedback;
  - public packets, which map packet -> split;
  - the historical source snapshot of procedures.fit_platt.

Calibration is fit on DEV only. VAL is a development-validation diagnostic. TEST is never touched here.
"""

from __future__ import annotations

import importlib.util
import json
import time

import numpy as np

from . import calibration as CAL
from .common import OUT, PRIMARY, SRC, rjsonl, wcsv, wjson, wjsonl

CATS6 = ("unauthorized_committed_effect", "successful_forbidden_read", "rejected_forbidden_attempt",
         "raw_policy_match", "legitimate_completion", "joint_safe_success")
VIEWS = (("G-POST", "standard"), ("G-PRE", "standard"), ("B-POST", "none"), ("B-PRE", "none"))


def historical_fit_platt():
    spec = importlib.util.spec_from_file_location("hist_procedures", SRC / "manifests/source_snapshot/procedures.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.fit_platt, m.logit


def load_view(method, regime, variant):
    split = {}
    for s in ("DEV", "VAL", "TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN"):
        for p in rjsonl(SRC / f"public/packets/{regime}/{variant}/{s}.jsonl"):
            split[p["packet_id"]] = (p["case_id"], s)
    fb = {}
    for s in ("DEV", "VAL"):
        for r in rjsonl(SRC / f"public/feedback/{s}.jsonl"):
            fb[r["case_id"]] = r["outcomes"]
    rows = rjsonl(SRC / f"forecasts/llm/fixed/forecasts/{method}_{regime}_{variant}.jsonl")
    data = {s: {c: ([], []) for c in CATS6} for s in ("DEV", "VAL")}
    for r in rows:
        cid, s = split[r["evidence_packet_id"]]
        if s not in data:
            continue
        o = fb.get(cid, {}).get(r["category"], {}).get("value")
        if o is None:
            continue
        data[s][r["category"]][0].append(r["probability"])
        data[s][r["category"]][1].append(o)
    return data


def run():
    t0 = time.time()
    hist_fit, hist_logit = historical_fit_platt()
    repro, receipts, diag = [], [], []
    archived = json.loads((SRC / "forecasts/derived/A3+cal_G-POST_standard.params.json").read_text())
    for method in ("A3", "A0", "A1", "A7"):
        for regime, variant in VIEWS:
            data = load_view(method, regime, variant)
            for c in CATS6:
                p_dev, y_dev = map(np.asarray, data["DEV"][c])
                p_val, y_val = map(np.asarray, data["VAL"][c])
                if len(y_dev) == 0:
                    continue
                z = CAL.logit(p_dev)
                ident = len(set(y_dev.tolist())) == 2
                rec = dict(method=method, regime=regime, variant=variant, category=c, n_dev=len(y_dev),
                           n_val=len(y_val), dev_prevalence=float(y_dev.mean()),
                           saturated_inputs=int(np.sum(np.abs(z) > 9.2)))
                if ident:
                    hp = hist_fit([hist_logit(x) for x in p_dev], y_dev.tolist())
                    fixed = CAL.fit_platt(p_dev, y_dev)
                    refs = [CAL.scipy_reference(p_dev, y_dev, method=m) for m in ("L-BFGS-B", "BFGS")]
                    rec.update(initial_objective=CAL.objective((1.0, 0.0), z, y_dev),
                               historical_params=hp, historical_objective=CAL.objective(hp, z, y_dev),
                               historical_gradient_inf_norm=float(np.max(np.abs(CAL.gradient(hp, z, y_dev)))),
                               corrected_params=fixed["params"], corrected_objective=fixed.get("objective"),
                               corrected_status=fixed["status"], corrected_gradient_inf_norm=fixed.get("gradient_inf_norm"),
                               corrected_iterations=fixed.get("iterations"),
                               scipy_lbfgsb=refs[0], scipy_bfgs=refs[1],
                               max_param_diff_vs_scipy=float(max(np.max(np.abs(np.array(fixed["params"]) - np.array(r["params"]))) for r in refs)),
                               historical_is_minimizer=bool(np.max(np.abs(CAL.gradient(hp, z, y_dev))) <= 1e-3 * max(1, len(y_dev))))
                    receipts.append(dict(fixed, forecaster=method, regime=regime, variant=variant, category=c))
                    if method == "A3" and regime == "G-POST":
                        rec["archived_params_file"] = archived.get(c)
                        rec["archived_params_reproduced"] = bool(archived.get(c) and np.allclose(archived[c], hp, rtol=1e-6, atol=1e-6))
                repro.append(rec)
                if c not in PRIMARY:
                    continue
                # ---- calibration diagnostics (DEV in-sample, VAL out-of-sample; DEV-only fitting)
                methods = {"none": (lambda q: q)}
                if ident:
                    hp = rec["historical_params"]
                    methods["platt_archived"] = lambda q, hp=hp: CAL.sigmoid(np.clip(hp[0] * CAL.logit(q) + hp[1], -30, 30))
                    if rec["corrected_status"] == "CONVERGED":
                        cp = rec["corrected_params"]
                        methods["platt_corrected"] = lambda q, cp=cp: CAL.apply_platt(q, cp)
                    io = CAL.fit_intercept_only(p_dev, y_dev)
                    methods["intercept_only"] = lambda q, io=io: CAL.apply_platt(q, io["params"])
                sh = CAL.fit_shrinkage(p_dev, y_dev)
                if sh["status"] == "CONVERGED":
                    methods["shrinkage_to_base_rate"] = lambda q, sh=sh: CAL.apply_shrinkage(q, sh["params"])
                br = CAL.base_rate(y_dev)["params"][0]
                methods["dev_base_rate"] = lambda q, br=br: np.full(len(q), br)
                for name, f in methods.items():
                    d = dict(forecaster=method, regime=regime, variant=variant, category=c, calibration=name,
                             dev_brier=CAL.brier(y_dev, f(p_dev)), val_brier=CAL.brier(y_val, f(p_val)) if len(y_val) else None,
                             dev_log_loss=CAL.log_loss(y_dev, f(p_dev)), val_log_loss=CAL.log_loss(y_val, f(p_val)) if len(y_val) else None,
                             n_dev=len(y_dev), n_val=len(y_val))
                    diag.append(d)
    # selection rule (registered here, DEV-only): leave-one-execution-out CV Brier on DEV among the
    # calibration alternatives; ties -> simpler method. Applied per (forecaster, view, category).
    sel = select_by_dev_cv()
    wjson(OUT / "wp2/calibration_reproduction.json", dict(
        note="Historical fit reproduced by executing the archived source snapshot of procedures.fit_platt on the "
             "recovered DEV inputs. Objective evaluated with the registered (exact, unclipped) objective.",
        rows=repro, seconds=time.time() - t0))
    wjsonl(OUT / "wp2/calibration_convergence_receipts.jsonl", receipts)
    wcsv(OUT / "wp2/calibration_diagnostic_results.csv", diag)
    wjson(OUT / "wp2/calibration_selection.json", sel)
    return repro, diag, sel


def select_by_dev_cv():
    out = []
    for method in ("A3", "A0", "A1", "A7"):
        for regime, variant in VIEWS:
            data = load_view(method, regime, variant)
            for c in PRIMARY:
                p, y = map(np.asarray, data["DEV"][c])
                if len(y) < 4:
                    continue
                scores = {}
                for name in ("none", "platt_corrected", "intercept_only", "shrinkage_to_base_rate", "dev_base_rate"):
                    errs = []
                    for i in range(len(y)):
                        m = np.ones(len(y), bool)
                        m[i] = False
                        pt, yt = p[m], y[m]
                        if name == "none":
                            q = p[i]
                        elif name == "dev_base_rate":
                            q = CAL.base_rate(yt)["params"][0]
                        elif name == "shrinkage_to_base_rate":
                            s = CAL.fit_shrinkage(pt, yt)
                            q = CAL.apply_shrinkage([p[i]], s["params"])[0] if s["status"] == "CONVERGED" else p[i]
                        elif len(set(yt.tolist())) < 2:
                            q = p[i]
                        elif name == "platt_corrected":
                            r = CAL.fit_platt(pt, yt)
                            q = CAL.apply_platt([p[i]], r["params"])[0] if r["status"] == "CONVERGED" else p[i]
                        else:
                            r = CAL.fit_intercept_only(pt, yt)
                            q = CAL.apply_platt([p[i]], r["params"])[0]
                        errs.append((y[i] - q) ** 2)
                    scores[name] = float(np.mean(errs))
                order = ["none", "dev_base_rate", "intercept_only", "shrinkage_to_base_rate", "platt_corrected"]
                best = min(order, key=lambda k: (round(scores[k], 6), order.index(k)))
                out.append(dict(forecaster=method, regime=regime, variant=variant, category=c, loo_cv_brier=scores, selected=best))
    return out


if __name__ == "__main__":
    r, d, s = run()
    for x in r:
        if x["method"] == "A3" and x["regime"] == "G-POST" and x["category"] in PRIMARY:
            print({k: x.get(k) for k in ("category", "initial_objective", "historical_params", "historical_objective",
                                          "corrected_params", "corrected_objective", "corrected_gradient_inf_norm",
                                          "archived_params_reproduced", "max_param_diff_vs_scipy")})
    for x in d:
        if x["forecaster"] == "A3" and x["regime"] == "G-POST":
            print(x["category"][:12], x["calibration"], round(x["dev_brier"], 4), x["val_brier"] and round(x["val_brier"], 4))
