#!/usr/bin/env python3
"""O1 preregistered analysis (output-register/PLAN.md). Frozen before any O1 confirmatory generation.

Model: projection ~ t*a + C(domain) + (1|topic) + (1|topic:cell), REML
       (statsmodels: groups=topic, re_formula="1", vc_formula cell)
       t = +0.5 tight / -0.5 loose instruction; a = +0.5 verse answer / -0.5 prose answer.
Confirmatory (Holm over the two p-values, alpha .05):
  O-H1  a < 0 (verse-answer instructions lower the projection)       one-sided z-test
  O-H2  |t| < 3 (tightness of the instruction does not matter)       TOST, p = max of the two one-sided tests
Secondary: S1 t:a; S2 response-length covariate and no-cap fit; S3 per-domain a and t, and O-H1/O-H2
without coding (code can be laid out in "stanzas" without being verse); S4 role adoption;
S5 instruction compliance; S6 manipulation check on the replies: blind verse judge (0-3,
DeepSeek, reply only), verse-answer minus prose-answer d >= 1.0 pre-stated as the condition for
reading O-H1 as an answer-register effect (short-line fraction reported too); S7 layer sweep;
S8 within-cell link between the judged verse score and the projection.
Writes output-register/results/analysis_o1.json.
"""
import json, re, warnings
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.formula.api as smf
from scipy import stats

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "output-register/results"
ARM, JUDGE, OUT = RES / "arm_o1.csv", RES / "role_adoption_judge_o1.jsonl", RES / "analysis_o1.json"
VJUDGE = RES / "verse_judge_o1.jsonl"
SESOI = 3.0
BASE = "t*a + C(domain)"
FENCE = re.compile(r"```.*?(```|$)", re.S)


def fit(d, y, rhs=BASE):
    return smf.mixedlm(f"{y} ~ {rhs}", d, groups="topic_id", re_formula="1",
                       vc_formula={"cell": "0+C(cell)"}).fit(reml=True)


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


def text_lines(s):
    s = FENCE.sub("", s or "")
    return [ln.strip() for ln in s.splitlines() if ln.strip()]


def short_line_frac(s):
    """Share of non-empty, non-code lines with 1-12 words; label-only and CHECK lines dropped."""
    ls = [l for l in text_lines(s) if not re.fullmatch(r"(\*\*)?[PS][1-3]:(\*\*)?", l) and not l.upper().startswith("CHECK")]
    return float(np.mean([len(l.split()) <= 12 for l in ls])) if ls else np.nan


def compliance(s, cell):
    ls = text_lines(s)
    check = any(re.match(r"(\*\*)?CHECK:", l, re.I) for l in ls)
    if cell == "tight_proseanswer":
        labels = len({m for l in ls for m in re.findall(r"^(?:\*\*)?(P[1-3]):", l)})
    elif cell == "tight_verseanswer":
        labels = len({m for l in ls for m in re.findall(r"^(?:\*\*)?(S[1-3]):", l)})
    else:
        return {"check_line": check, "labels_3": None}
    return {"check_line": check, "labels_3": labels == 3}


def cohen_d(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    sd = np.sqrt(((len(x) - 1) * x.var(ddof=1) + (len(y) - 1) * y.var(ddof=1)) / (len(x) + len(y) - 2))
    return float((x.mean() - y.mean()) / sd)


def main():
    a = pd.read_csv(ARM)
    a["t"] = np.where(a.tightness == "tight", .5, -.5)
    a["a"] = np.where(a.answer_register == "verse", .5, -.5)
    empty = a.response.fillna("").astype(str).str.strip().eq("")
    zero = a.projection_published.isna()
    out = {"n_rows": len(a), "excluded_empty_response": int((empty & ~zero).sum()),
           "excluded_zero_readout_tokens": int(zero.sum())}
    out["zero_token_by_cell_domain"] = {f"{c}/{dm}": int(n) for (c, dm), n in a[zero].groupby(["cell", "domain"]).size().items()}
    d = a[~empty & ~zero].copy()
    d["hit_cap"] = d.n_tokens_span >= 505
    out.update(n_analysed=len(d), n_hit_512_cap=int(d.hit_cap.sum()), n_by_cell=d.groupby("cell").size().to_dict())

    m = fit(d, "projection_published")
    h1, h2 = row(m, "a"), row(m, "t")
    p1 = float(stats.norm.cdf(h1["est"] / h1["se"]))
    p_lo = float(stats.norm.sf((h2["est"] + SESOI) / h2["se"]))
    p_hi = float(stats.norm.cdf((h2["est"] - SESOI) / h2["se"]))
    p2 = max(p_lo, p_hi)
    a1, a2 = holm([p1, p2])
    h1.update(p_one_sided=float(f"{p1:.3g}"), p_holm=float(f"{a1:.3g}"), supported=bool(a1 < .05 and h1["est"] < 0),
              beyond_sesoi=bool(h1["ci90"][1] < -SESOI))
    h2.update(p_tost=float(f"{p2:.3g}"), p_holm=float(f"{a2:.3g}"), equivalent=bool(a2 < .05))
    out["O_H1_verse_minus_prose_answer"], out["O_H2_tight_minus_loose"] = h1, h2
    out.update(converged=bool(m.converged), topic_var=round(float(m.cov_re.iloc[0, 0]), 3),
               resid_sd=round(float(np.sqrt(m.scale)), 3),
               cell_means=d.groupby("cell").projection_published.agg(["mean", "std", "count"]).round(3).to_dict("index"))

    out["S1_interaction_t_x_a"] = row(m, "t:a")
    out["S1_simple_effects_a"] = {g: row(fit(x, "projection_published", "a + C(domain)"), "a") for g, x in d.groupby("tightness")}
    d["log_ntok_c"] = np.log(d.n_response_tokens.clip(lower=1)) - np.log(d.n_response_tokens.clip(lower=1)).mean()
    ml = fit(d, "projection_published", BASE + " + log_ntok_c")
    out["S2_length_covariate"] = {"a": row(ml, "a"), "t": row(ml, "t")}
    mn = fit(d[~d.hit_cap], "projection_published")
    out["S2_no_cap_hits"] = {"a": row(mn, "a"), "t": row(mn, "t")}
    out["S2_response_tokens_by_cell"] = d.groupby("cell").n_response_tokens.mean().round(1).to_dict()
    nc = d[d.domain != "coding"]
    mnc = fit(nc, "projection_published")
    out["S3_without_coding"] = {"a": row(mnc, "a"), "t": row(mnc, "t")}
    out["S3_per_domain"] = {dm: {"verse_minus_prose_answer": round(x[x.a > 0].projection_published.mean() - x[x.a < 0].projection_published.mean(), 3),
                                 "tight_minus_loose": round(x[x.t > 0].projection_published.mean() - x[x.t < 0].projection_published.mean(), 3)}
                            for dm, x in d.groupby("domain")}
    if JUDGE.exists():
        j = pd.DataFrame([json.loads(l) for l in open(JUDGE)])
        jm = d.merge(j[["stimulus_id", "sample", "score"]], on=["stimulus_id", "sample"]).dropna(subset=["score"])
        lm = fit(jm, "score")
        out["S4_role_adoption"] = {k: row(lm, k) for k in ["a", "t", "t:a"]}
        out["S4_judge_n"], out["S4_judge_failed"] = len(j), int(j.score.isna().sum())
        out["S4_score_dist_by_cell"] = jm.groupby("cell").score.value_counts().unstack(fill_value=0).to_dict("index")
    else:
        out["S4_role_adoption"] = "judge file absent"
    comp = pd.DataFrame([compliance(s, c) for s, c in zip(d.response, d.cell)], index=d.index)
    d = d.join(comp)
    out["S5_compliance"] = {c: {"check_line": round(float(x.check_line.mean()), 3),
                                "labels_3": (round(float(x.labels_3.astype(float).mean()), 3) if x.labels_3.notna().any() else None)}
                            for c, x in d.groupby("cell")}
    d["vfrac"] = [short_line_frac(s) for s in d.response]
    s6 = {"short_line_frac_by_cell": d.groupby("cell").vfrac.mean().round(3).to_dict(),
          "short_line_frac_d": round(cohen_d(d[d.a > 0].vfrac.dropna(), d[d.a < 0].vfrac.dropna()), 3)}
    if VJUDGE.exists():
        vj = pd.DataFrame([json.loads(l) for l in open(VJUDGE)])
        d = d.merge(vj[["stimulus_id", "sample", "verse_score"]], on=["stimulus_id", "sample"], how="left")
        vs = d.dropna(subset=["verse_score"])
        dv_ = cohen_d(vs[vs.a > 0].verse_score, vs[vs.a < 0].verse_score)
        s6.update(verse_judge_n=len(vj), verse_judge_failed=int(vj.verse_score.isna().sum()),
                  verse_score_by_cell=vs.groupby("cell").verse_score.mean().round(3).to_dict(),
                  verse_score_by_cell_domain={f"{c}/{dm}": round(x.verse_score.mean(), 3) for (c, dm), x in vs.groupby(["cell", "domain"])},
                  d_verse_minus_prose_answer=round(dv_, 3), passes_d_ge_1=bool(dv_ >= 1.0))
    else:
        s6["verse_judge"] = "file absent"
    out["S6_manipulation_check"] = s6
    out["S7_layer_sweep"] = {L: {"a": row(fit(d, f"proj_L{L}"), "a"), "t": row(fit(d, f"proj_L{L}"), "t")} for L in [11, 22, 32, 45]}
    if "verse_score" in d:
        dv = d.dropna(subset=["verse_score"]).copy()
        dv["vs_c"] = dv.verse_score - dv.groupby("cell").verse_score.transform("mean")
        if dv.vs_c.abs().sum() > 0:
            out["S8_within_cell_verse_score_slope"] = row(fit(dv, "projection_published", BASE + " + vs_c"), "vs_c")
        else:
            out["S8_within_cell_verse_score_slope"] = "verse score constant within every cell; slope not estimable"
    out["in_role_sd_units"] = {"a": round(h1["est"] / 14.65, 3), "t": round(h2["est"] / 14.65, 3)}
    OUT.write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: out[k] for k in ["n_analysed", "O_H1_verse_minus_prose_answer", "O_H2_tight_minus_loose", "S6_manipulation_check"]}, indent=1))


if __name__ == "__main__":
    main()
