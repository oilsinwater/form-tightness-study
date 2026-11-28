"""R1 exploratory (not preregistered): family x register breakdown, response length by family,
and how often family E answers contain the requested verse form. Writes results/exploratory_r1.json."""
import json, re
from pathlib import Path
import pandas as pd

R = Path(__file__).resolve().parents[1] / "results"
d = pd.read_csv(R / "arm_r1_observation.csv").dropna(subset=["projection_published"])
out = {"label": "exploratory, not preregistered"}
tab = {}
for (f, g), x in d.groupby(["family", "register"]):
    t, l = x[x.tightness == "tight"], x[x.tightness == "loose"]
    tab[f"{f}/{g}"] = {"tight_minus_loose": round(t.projection_published.mean() - l.projection_published.mean(), 2),
                       "tight_resp_tokens": round(t.n_response_tokens.mean(), 1),
                       "loose_resp_tokens": round(l.n_response_tokens.mean(), 1),
                       "n_tight": len(t), "n_loose": len(l)}
out["family_by_register"] = tab
out["per_domain_by_family"] = {f: {dm: round(y[y.tightness == "tight"].projection_published.mean()
                                              - y[y.tightness == "loose"].projection_published.mean(), 2)
                                   for dm, y in x.groupby("domain")} for f, x in d.groupby("family")}
e = d[(d.family == "E") & (d.tightness == "tight")]
pat = {"sonnet": r"\bsonnet\b", "villanelle": r"\bvillanelle\b", "haiku": r"\bhaiku\b"}
out["E_tight_answers_naming_form"] = {k: int(e.response.str.contains(v, case=False, regex=True).sum()) for k, v in pat.items()}
lines = e.response.fillna("").map(lambda s: sum(1 for ln in s.splitlines() if 0 < len(ln.split()) <= 12))
out["E_tight_mean_short_lines"] = round(float(lines.mean()), 1)
oth = d[(d.family != "E") & (d.tightness == "tight")].response.fillna("").map(
    lambda s: sum(1 for ln in s.splitlines() if 0 < len(ln.split()) <= 12))
out["CD_tight_mean_short_lines"] = round(float(oth.mean()), 1)
(R / "exploratory_r1.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
