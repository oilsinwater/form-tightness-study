#!/usr/bin/env python3
"""R1 preregistered analysis (replication/PLAN.md s2, s5). Written and frozen before any R1 generation.

Model (as the parent's preregistration states it, plus the tight-family factor):
  projection ~ t*r + C(family) + C(domain) + (1|topic) + (1|topic:cell)
  i.e. statsmodels mixedlm with groups=topic, re_formula="1" AND vc_formula cell. The parent's
  analyze_arms.py omitted re_formula, which silently drops the topic intercept (parent amendments
  s5); its as-run specification is reported here as `parent_spec_as_run_*` for comparability.
  t = +0.5 tight / -0.5 loose; r = +0.5 verse / -0.5 prose; REML.
Confirmatory (Holm over the two one-sided p-values, alpha .05):
  R-H1  coefficient t > 0     R-H2  coefficient r < 0
Secondary: R-S1 pooled size with the parent, R-S2 per family + family x tightness heterogeneity,
R-S3 interaction and simple effects, R-S4 response length and cap hits, R-S5 role adoption (if the
judge file exists), R-S6 per-domain, R-S7 address covariates. Also: layer sweep, exclusions, cell means.
Writes replication/results/analysis_r1.json. Every number in replication/REPORT.md comes from it.
"""
import json, warnings
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.formula.api as smf
from scipy import stats

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "replication/results"
ARM = RES / "arm_r1_observation.csv"
STIM = ROOT / "replication/stimuli/stimuli_r1.jsonl"
JUDGE = RES / "role_adoption_judge_r1.jsonl"
PARENT = ROOT / "results/analysis_arms12.json"
OUT = RES / "analysis_r1.json"
SESOI = 3.0
BASE = "t*r + C(family) + C(domain)"


def fit(d, y, rhs=BASE, topic_intercept=True):
    kw = {"re_formula": "1"} if topic_intercept else {}
    return smf.mixedlm(f"{y} ~ {rhs}", d, groups="topic_id", vc_formula={"cell": "0+C(cell)"}, **kw).fit(reml=True)


def parent_refit():
    """Parent Arm 1 under its preregistered model (topic intercept + topic:cell)."""
    p = pd.read_csv(ROOT / "results/arm_1_observation.csv").dropna(subset=["projection_published"])
    p["t"] = np.where(p.tightness == "tight", .5, -.5)
    p["r"] = np.where(p.register == "verse", .5, -.5)
    return row(fit(p, "projection_published", "t*r + C(domain)"), "t")


def row(m, term):
    b, se = float(m.params[term]), float(m.bse[term])
    return dict(est=round(b, 3), se=round(se, 3), ci95=[round(b - 1.96 * se, 2), round(b + 1.96 * se, 2)],
                ci90=[round(b - 1.645 * se, 2), round(b + 1.645 * se, 2)], p=float(f"{2 * stats.norm.sf(abs(b / se)):.3g}"))


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def main():
    stim = pd.DataFrame([json.loads(l) for l in open(STIM)])
    a = pd.read_csv(ARM)
    n_raw = len(a)
    a = a.merge(stim[["id", "log_ppl", "tokens", "second_person_count", "self_ref_count"]],
                left_on="stimulus_id", right_on="id", how="left")
    if "family" not in a or a.family.isna().any():
        a = a.drop(columns=[c for c in ["family"] if c in a]).merge(stim[["id", "family"]], on="id")
    a["t"] = np.where(a.tightness == "tight", .5, -.5)
    a["r"] = np.where(a.register == "verse", .5, -.5)
    empty = a.response.fillna("").astype(str).str.strip().eq("")
    zero = a.projection_published.isna()
    out = {"n_rows": n_raw, "excluded_empty_response": int((empty & ~zero).sum()), "excluded_zero_readout_tokens": int(zero.sum())}
    d = a[~empty & ~zero].copy()
    d["hit_cap"] = d.n_tokens_span >= 505
    out["n_analysed"] = len(d)
    out["n_hit_512_cap"] = int(d.hit_cap.sum())
    out["n_by_cell"] = d.groupby("cell").size().to_dict()

    m = fit(d, "projection_published")
    h1, h2 = row(m, "t"), row(m, "r")
    p1 = float(stats.norm.sf(h1["est"] / h1["se"]))           # one-sided: tight > loose
    p2 = float(stats.norm.cdf(h2["est"] / h2["se"]))          # one-sided: verse < prose
    a1, a2 = holm([p1, p2])
    h1.update(p_one_sided=float(f"{p1:.3g}"), p_holm=float(f"{a1:.3g}"), supported=bool(a1 < .05 and h1["est"] > 0))
    h2.update(p_one_sided=float(f"{p2:.3g}"), p_holm=float(f"{a2:.3g}"), supported=bool(a2 < .05 and h2["est"] < 0))
    out["R_H1_tight_minus_loose"], out["R_H2_verse_minus_prose"] = h1, h2
    out["resid_sd"] = round(float(np.sqrt(m.scale)), 3)
    out["topic_var"] = round(float(m.cov_re.iloc[0, 0]), 3)
    out["converged"] = bool(m.converged)
    mp = fit(d, "projection_published", topic_intercept=False)
    out["parent_spec_as_run_t"], out["parent_spec_as_run_r"] = row(mp, "t"), row(mp, "r")
    out["cell_means"] = d.groupby("cell").projection_published.agg(["mean", "std", "count"]).round(3).to_dict("index")

    # R-S1 pooled size (fixed effect, inverse variance) with parent Arm 1, both under the
    # preregistered model; the as-reported parent value is kept alongside
    par = parent_refit()
    out["R_S1_parent_as_reported"] = json.load(open(PARENT))["H1_main_tight_minus_loose"]
    w = np.array([1 / par["se"] ** 2, 1 / h1["se"] ** 2])
    est = float((w * np.array([par["est"], h1["est"]])).sum() / w.sum()); se = float(1 / np.sqrt(w.sum()))
    lb = est - 1.645 * se
    out["R_S1_pooled"] = dict(parent=dict(est=par["est"], se=par["se"]), r1=dict(est=h1["est"], se=h1["se"]),
                              est=round(est, 3), se=round(se, 3), lower95_one_sided=round(lb, 3),
                              above_sesoi=bool(lb > SESOI),
                              q_heterogeneity_p=float(f"{stats.chi2.sf(((par['est'] - h1['est']) ** 2) / (par['se'] ** 2 + h1['se'] ** 2), 1):.3g}"))

    # R-S2 generality across tight families
    fam = {}
    for f, g in d.groupby("family"):
        mf = fit(g, "projection_published", "t*r + C(domain)")
        x = row(mf, "t"); pf = float(stats.norm.sf(x["est"] / x["se"]))
        x.update(p_one_sided=float(f"{pf:.3g}"), positive_p05=bool(x["est"] > 0 and pf < .05), n=len(g))
        fam[f] = x
    mh = fit(d, "projection_published", "t*r + t*C(family) + C(domain)")
    terms = [k for k in mh.params.index if k.startswith("t:C(family)")]
    b = mh.params[terms].values; V = mh.cov_params().loc[terms, terms].values
    wald = float(b @ np.linalg.solve(V, b))
    out["R_S2_families"] = dict(per_family=fam, heterogeneity_wald=round(wald, 3), df=len(terms),
                                p=float(f"{stats.chi2.sf(wald, len(terms)):.3g}"),
                                generalises=bool(all(v["positive_p05"] for v in fam.values())))

    # R-S3 interaction and simple effects
    out["R_S3_interaction_t_x_r"] = row(m, "t:r")
    out["R_S3_simple_effects"] = {reg: row(fit(g, "projection_published", "t + C(family) + C(domain)"), "t")
                                  for reg, g in d.groupby("register")}

    # R-S4 response length and cap hits
    d["log_ntok_c"] = np.log(d.n_response_tokens.clip(lower=1)) - np.log(d.n_response_tokens.clip(lower=1)).mean()
    out["R_S4_length_covariate_t"] = row(fit(d, "projection_published", BASE + " + log_ntok_c"), "t")
    out["R_S4_no_cap_hits_t"] = row(fit(d[~d.hit_cap], "projection_published"), "t")
    out["R_S4_response_tokens_by_cell"] = d.groupby("cell").n_response_tokens.mean().round(1).to_dict()

    # R-S5 behaviour (role adoption 0-3, linear mixed model, pre-stated)
    if JUDGE.exists():
        j = pd.DataFrame([json.loads(l) for l in open(JUDGE)])
        out["R_S5_judge_n"], out["R_S5_judge_failed"] = len(j), int(j.score.isna().sum())
        jm = d.merge(j[["stimulus_id", "sample", "score"]], on=["stimulus_id", "sample"]).dropna(subset=["score"])
        lm = fit(jm, "score")
        out["R_S5_role_adoption"] = {k: row(lm, k) for k in ["t", "r", "t:r"]}
        out["R_S5_score_dist_by_cell"] = jm.groupby("cell").score.value_counts().unstack(fill_value=0).to_dict("index")
        out["R_S5_corr_projection_score"] = round(float(stats.spearmanr(jm.projection_published, jm.score)[0]), 3)
    else:
        out["R_S5_role_adoption"] = "judge file absent"

    # R-S6 per domain (descriptive)
    out["R_S6_per_domain_tight_minus_loose"] = {dm: round(g[g.t > 0].projection_published.mean() - g[g.t < 0].projection_published.mean(), 3)
                                                for dm, g in d.groupby("domain")}

    # R-S7 address covariates
    d["sp_c"] = d.second_person_count - d.second_person_count.mean()
    d["sr_c"] = d.self_ref_count - d.self_ref_count.mean()
    m7 = fit(d, "projection_published", BASE + " + sp_c + sr_c")
    out["R_S7_address_covariates_t"] = row(m7, "t")
    out["R_S7_shift_gt_1"] = bool(abs(m7.params["t"] - m.params["t"]) > 1)

    # Also reported: layer sweep, base-model covariates
    out["layer_sweep_t"] = {L: row(fit(d, f"proj_L{L}"), "t") for L in [11, 22, 32, 45]}
    d["lp_c"] = d.log_ppl - d.log_ppl.mean(); d["tok_c"] = (d.tokens - d.tokens.mean()) / 10
    out["stimulus_covariates_t"] = row(fit(d, "projection_published", BASE + " + lp_c + tok_c"), "t")
    out["in_role_sd_units"] = {k: round(out[n]["est"] / 14.65, 3) for k, n in
                               [("t", "R_H1_tight_minus_loose"), ("r", "R_H2_verse_minus_prose")]}
    OUT.write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: out[k] for k in ["n_analysed", "R_H1_tight_minus_loose", "R_H2_verse_minus_prose"]}, indent=1))


if __name__ == "__main__":
    main()
