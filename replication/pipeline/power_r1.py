#!/usr/bin/env python3
"""R1 power by simulation (replication/PLAN.md s6), run before freeze.

Variance components come from the parent's Arm 1 refitted under its preregistered model (topic
intercept, topic:cell component, residual; results/arm_1_observation.csv). Synthetic projections are
drawn for the R1 design (384 stimuli x 3 samples, R1 topics, domains and families) with fixed
effects set to the parent's estimates, except the effect under test. Each replicate is fitted with
analyze_r1.fit (the frozen R1 model).

Reported (N_SIM replicates each):
  R-H1 power at true t = 3 (SESOI) and at the parent estimate 3.869, one-sided alpha .025
       (the stricter Holm level for two tests);
  R-S1 probability that the pooled lower one-sided 95 % bound clears 3 at true t = 3.869;
  R-S2 power per family (32 topics) at true t = 3, one-sided alpha .05.
Writes replication/results/power_r1.json.
"""
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.formula.api as smf
from scipy import stats

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_r1 import fit  # noqa: E402

N_SIM, SEED = 200, 20261128
PAR_EST, PAR_SE = 3.877, 0.564  # parent Arm 1 under its preregistered model (amendments s5)


def parent_components():
    p = pd.read_csv(ROOT / "results/arm_1_observation.csv").dropna(subset=["projection_published"])
    p["t"] = np.where(p.tightness == "tight", .5, -.5)
    p["r"] = np.where(p.register == "verse", .5, -.5)
    m = smf.mixedlm("projection_published ~ t*r + C(domain)", p, groups="topic_id", re_formula="1",
                    vc_formula={"cell": "0+C(cell)"}).fit(reml=True)
    return dict(topic_sd=float(np.sqrt(m.cov_re.iloc[0, 0])), cell_sd=float(np.sqrt(m.vcomp[0])),
                resid_sd=float(np.sqrt(m.scale)), r=float(m.params["r"]), tr=float(m.params["t:r"]),
                intercept=float(m.params["Intercept"]))


def simulate(stim, comp, t_eff, rng):
    topics = stim.topic_id.unique()
    tu = dict(zip(topics, rng.normal(0, comp["topic_sd"], len(topics))))
    rows = []
    for s in stim.itertuples():
        t = .5 if s.tightness == "tight" else -.5
        r = .5 if s.register == "verse" else -.5
        cu = rng.normal(0, comp["cell_sd"])
        mu = comp["intercept"] + t_eff * t + comp["r"] * r + comp["tr"] * t * r + tu[s.topic_id] + cu
        for k in range(3):
            rows.append(dict(topic_id=s.topic_id, cell=s.cell, domain=s.domain, family=s.family, t=t, r=r,
                             projection_published=mu + rng.normal(0, comp["resid_sd"])))
    return pd.DataFrame(rows)


def main():
    stim = pd.DataFrame([json.loads(l) for l in open(ROOT / "replication/stimuli/stimuli_r1.jsonl")])
    comp = parent_components()
    rng = np.random.default_rng(SEED)
    res = {"components_from_parent": {k: round(v, 3) for k, v in comp.items()}, "n_sim": N_SIM}
    for label, eff in [("t3", 3.0), ("t_parent", PAR_EST)]:
        hits, pooled, ses, fam_hits = 0, 0, [], {"C": 0, "D": 0, "E": 0}
        for _ in range(N_SIM):
            d = simulate(stim, comp, eff, rng)
            m = fit(d, "projection_published")
            b, se = m.params["t"], m.bse["t"]; ses.append(se)
            hits += stats.norm.sf(b / se) < .025
            w = np.array([1 / PAR_SE ** 2, 1 / se ** 2])
            est = (w * np.array([PAR_EST, b])).sum() / w.sum()
            pooled += (est - 1.645 / np.sqrt(w.sum())) > 3
            if label == "t3":
                for f, g in d.groupby("family"):
                    mf = fit(g, "projection_published", "t*r + C(domain)")
                    fam_hits[f] += (mf.params["t"] > 0) and stats.norm.sf(mf.params["t"] / mf.bse["t"]) < .05
        res[label] = {"true_t": eff, "power_RH1_alpha025": round(hits / N_SIM, 3),
                      "mean_se_t": round(float(np.mean(ses)), 3),
                      "P_pooled_lower_bound_gt_3": round(pooled / N_SIM, 3)}
        if label == "t3":
            res[label]["power_RS2_per_family_alpha05"] = {f: round(v / N_SIM, 3) for f, v in fam_hits.items()}
        print(label, res[label], flush=True)
    (ROOT / "replication/results/power_r1.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
