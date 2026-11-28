"""Refit parent Arms 1-2 under the model the preregistration states (amendments s5).

prereg/preregistration.md specifies
    projection ~ tightness x register + domain + (1|topic) + (1|topic:cell)
pipeline/analyze_arms.py fitted smf.mixedlm(..., groups="topic_id", vc_formula={"cell": ...})
without re_formula. In statsmodels a vc_formula without re_formula drops the group's random
intercept, so the model as run was  ... + (1|topic:cell)  only. This script fits both and writes
results/refit_prereg_model.json. It changes no reported number; REPORT.md keeps the as-run values
and amendments s5 gives the comparison.
Run on the analysis host (reads ~/form-tightness/results like analyze_arms.py) or from a clone
with results/ present:  python pipeline/refit_prereg_model.py [results_dir]
"""
import json, os, sys, warnings
import numpy as np, pandas as pd, statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results")


def row(m, k):
    b, se = float(m.params[k]), float(m.bse[k])
    return dict(est=round(b, 3), se=round(se, 3), ci95=[round(b - 1.96 * se, 2), round(b + 1.96 * se, 2)],
                ci90=[round(b - 1.645 * se, 2), round(b + 1.645 * se, 2)])


def load(f):
    d = pd.read_csv(os.path.join(R, f)).dropna(subset=["projection_published"])
    d["t"] = np.where(d.tightness == "tight", .5, -.5)
    d["r"] = np.where(d.register == "verse", .5, -.5)
    return d


out = {}
a1 = load("arm_1_observation.csv")
for lab, kw in [("as_run", {}), ("preregistered", {"re_formula": "1"})]:
    m = smf.mixedlm("projection_published ~ t*r + C(domain)", a1, groups="topic_id",
                    vc_formula={"cell": "0+C(cell)"}, **kw).fit(reml=True)
    o = {k: row(m, k) for k in ["t", "r", "t:r"]}
    o["topic_var"] = round(float(m.cov_re.iloc[0, 0]), 3) if m.cov_re.size else None
    o["topic_cell_var"] = round(float(m.vcomp[0]), 3)
    o["resid_sd"] = round(float(np.sqrt(m.scale)), 3)
    o["converged"] = bool(m.converged)
    t = o["t"]
    o["H1_TOST_equivalent_pm3"] = bool(t["ci90"][0] > -3 and t["ci90"][1] < 3)
    o["H1_lower_one_sided_95"] = t["ci90"][0]
    out[f"arm1_{lab}"] = o
a2 = load("arm_2_capping.csv")
a2["cap"] = .5
a1c = a1.assign(cap=-.5)
both = pd.concat([a1c, a2], ignore_index=True)
for lab, kw in [("as_run", {}), ("preregistered", {"re_formula": "1"})]:
    # analyze_arms.py's Arm 2 model, verbatim apart from re_formula
    m = smf.mixedlm("projection_published ~ t*r*cap + C(domain)", both, groups="topic_id",
                    vc_formula={"cell": "0+C(cell)"}, **kw).fit(reml=True)
    out[f"arm2_{lab}"] = {"cap": row(m, "cap"), "t:cap": row(m, "t:cap"), "converged": bool(m.converged)}
json.dump(out, open(os.path.join(R, "refit_prereg_model.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
