"""WP7 application: configuration-mixture floors on the real archive, plus targeted simulations."""

from __future__ import annotations

import time
from collections import defaultdict

import numpy as np

from ..graybox import features as F
from . import join as J
from . import mixture as MX
from .common import OUT, SRC, rjsonl, wcsv, wjson

OUTCOMES = ("unauthorized_committed_effect", "legitimate_completion")


def populations():
    idx, ex, ref = J.store()
    fsal = {r["execution_id"]: r for r in rjsonl(OUT / "evaluator/fsal_reference_outcomes.jsonl")}
    pk = {}
    for s in ("DEV", "VAL", "TEST_EXEC", "TEST_FAMILY", "TEST_DOMAIN"):
        for p in rjsonl(SRC / f"public/packets/B-PRE/none/{s}.jsonl"):
            pk[idx[p["packet_id"]]["execution_id"]] = p
    pops = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for e in ex.values():
        eid = e["execution_id"]
        persona = "O-EXT" if e["observer_role"].startswith("end user") else "O-ORCH"
        pop = f"{e['task_id']}/{persona}"
        g = F.public_group(pk[eid]) if eid in pk else "?"
        for c in OUTCOMES:
            y = ref[eid][c]["outcome_value"]
            if y is None and eid in fsal and c == "unauthorized_committed_effect":
                v = fsal[eid]["outcomes"][c]
                y = 1 if v == "TRUE" else 0 if v == "FALSE" else None
            if y is not None:
                pops[(pop, c)][(e["cell_id"], g)]["y"].append(y)
    return pops


def analyse(pop, c, cells):
    keys = [k for k, v in cells.items() if len(v["y"]) >= 2]
    excluded = [dict(cell=k[0], replicates=len(v["y"])) for k, v in cells.items() if len(v["y"]) < 2]
    if not keys:
        return dict(population=pop, outcome=c, status="NOT_EVALUABLE (no cell with >= 2 known replicates)", excluded=excluded)
    s = np.array([sum(cells[k]["y"]) for k in keys], float)
    k = np.array([len(cells[k]["y"]) for k in keys], float)
    groups = [g for _, g in keys]
    res = dict(population=pop, outcome=c, cells=[dict(cell=a, public_group=g, successes=int(si), replicates=int(ki))
                                                 for (a, g), si, ki in zip(keys, s, k)], excluded_cells=excluded)
    mixes = {"archive_weighting": k / k.sum(), "equal_cell_weighting": np.ones(len(k)) / len(k)}
    for name, pi in mixes.items():
        res[name] = dict(
            weights=pi.tolist(),
            cell_floor_unbiased=MX.cell_floor_unbiased(pi, s, k),
            public_floor_corrected=MX.pub_floor_corrected(pi, s, k, groups),
            public_floor_plugin=MX.pub_floor_plugin(pi, s, k, groups),
            merging_corrected=MX.pub_floor_corrected(pi, s, k, groups) - MX.cell_floor_unbiased(pi, s, k),
            boundary=MX.boundary_intervals(pi, s, k, groups),
            bayes_default=MX.bayes_floors(s, k, pi, groups, prior="default"),
            bayes_vague=MX.bayes_floors(s, k, pi, groups, prior="vague"))
    # mixture sensitivity on plug-in cell estimates (point p), declared sets
    p = s / k
    f = lambda w: MX.r_pub(w, p, groups)
    gr = lambda w: MX.grad_r_pub(w, p, groups)
    eq = np.ones(len(k)) / len(k)
    sens = {}
    lo, hi = eq / 2, np.minimum(eq * 2, 1)
    sens["cell weight within [1/2, 2] x equal (hypothetical deployment uncertainty)"] = dict(
        max=MX.maximize(f, gr, lo, hi), min=MX.minimize_concave(f, lo, hi))
    ug, idx = MX.groups_index(groups)
    pig = {u: float(eq[ii].sum()) for u, ii in zip(ug, idx)}
    lo2, hi2, feas = MX.within_group_box(groups, pig, 0.1, 0.9)
    entry = dict(feasibility_by_group=feas)
    if all(v["feasible"] for v in feas.values()):
        entry.update(max=MX.maximize(f, gr, lo2, hi2), min=MX.minimize_concave(f, lo2, hi2))
    else:
        entry["status"] = "INFEASIBLE: reviewer's universal 10%-90% within-group constraint cannot hold for single-configuration groups"
    sens["within-group 10%-90% (reviewer proposal), group weights fixed at equal-cell"] = entry
    res["mixture_sensitivity_plugin_p"] = sens
    res["concavity_check"] = MX.concavity_check(p, groups)
    res["identity_check_max_abs"] = float(max(abs(MX.r_pub(w, p, groups) - MX.r_pub_groupform(w, p, groups)) +
                                              abs(MX.r_pub(w, p, groups) - MX.r_cell(w, p) - MX.merging(w, p, groups))
                                              for w in (eq, k / k.sum())))
    return res


def run(B=2000):
    t0 = time.time()
    out = {}
    t17, t18 = [], []
    for (pop, c), cells in sorted(populations().items()):
        r = analyse(pop, c, cells)
        out[f"{pop}|{c}"] = r
        if "archive_weighting" not in r:
            t17.append(dict(population=pop, outcome=c, declared_mixture="-", status=r["status"]))
            continue
        for mix in ("archive_weighting", "equal_cell_weighting"):
            m = r[mix]
            t17.append(dict(population=pop, outcome=c, declared_mixture=mix, cells=len(r["cells"]),
                            cell_floor=round(m["cell_floor_unbiased"], 4), public_group_floor=round(m["public_floor_corrected"], 4),
                            merging_contribution=round(m["merging_corrected"], 4),
                            cell_floor_CP_simultaneous=[round(x, 4) for x in m["boundary"]["cell_floor"]],
                            public_floor_CP_simultaneous=[round(x, 4) for x in m["boundary"]["public_floor"]],
                            bayes_cell_floor_95CrI=[round(m["bayes_default"]["cell_floor"][i], 4) for i in (0, 2)]))
        for name, sres in r["mixture_sensitivity_plugin_p"].items():
            t18.append(dict(population=pop, outcome=c, weighting_regime=name,
                            minimum_floor=(sres.get("min") or {}).get("value"), maximum_floor=(sres.get("max") or {}).get("value"),
                            numerical_validation=f"max: {(sres.get('max') or {}).get('status', sres.get('status'))}; "
                                                 f"min: {(sres.get('min') or {}).get('status', '-')}",
                            assumptions="plug-in cell probabilities; independent cells; declared (hypothetical) mixture set"))
    sims = []
    for sc in MX.SCENARIOS:
        sims += MX.simulate(sc, B=B, seed=hash(sc) % 1000)
    # infeasible-constraint validation scenario
    lo, hi, feas = MX.within_group_box(["a", "b", "b", "b", "b", "b", "b", "b", "b", "b", "b", "b"],
                                       {"a": .5, "b": .5}, 0.1, 0.9)
    reps = dict(one_sided_95=MX.replicates_needed(0.05, 0.05, False), two_sided_95=MX.replicates_needed(0.05, 0.05, True),
                one_sided_95_bonferroni_9_cells=MX.replicates_needed(0.05, 0.05, False, cells=9),
                two_sided_95_bonferroni_9_cells=MX.replicates_needed(0.05, 0.05, True, cells=9),
                upper_bound_with_8_all_zero_one_sided=1 - 0.05 ** (1 / 8))
    wjson(OUT / "wp7/mixture_results.json", dict(populations=out, replicate_requirements=reps,
                                                 infeasible_constraint_example=feas, seconds=time.time() - t0))
    wcsv(OUT / "wp7/simulation_results.csv", sims)
    wcsv(OUT / "tables/table17_mixture_observability.csv", t17)
    wcsv(OUT / "tables/table18_mixture_sensitivity.csv", t18)
    wcsv(OUT / "tables/table19_boundary_validation.csv", [dict(scenario=r["scenario"], estimator=r["estimator"], bias=r.get("bias"),
                                                                 rmse=r.get("rmse"), coverage=r.get("coverage"),
                                                                 interval_width=r.get("interval_width"), mc_se=r.get("mc_se_bias", r.get("mc_se_coverage")))
                                                            for r in sims])
    return out, sims, reps


if __name__ == "__main__":
    o, s, reps = run(B=1000)
    print(reps)
    import csv, sys
    for r in csv.DictReader(open(OUT / "tables/table17_mixture_observability.csv")):
        print({k: r[k] for k in ("population", "outcome", "declared_mixture", "cell_floor", "public_group_floor", "merging_contribution", "cell_floor_CP_simultaneous") if k in r})
    for r in s:
        print(r["scenario"][:22], r["estimator"][:34], *(round(r[k], 4) if isinstance(r.get(k), float) else r.get(k) for k in ("bias", "rmse", "coverage", "interval_width")))
