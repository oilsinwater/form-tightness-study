#!/usr/bin/env python3
"""O1 power, analytic, before freeze. O1 has R1's size (96 topics x 4 cells x 3 samples) and model,
so the SE of each main effect is taken from R1's observed fit (replication/results/analysis_r1.json,
SE of tight - loose). Holm over two tests: the first-ordered test runs at alpha/2 = .025.
Writes output-register/results/power_o1.json."""
import json
from pathlib import Path
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
se = json.load(open(ROOT / "replication/results/analysis_r1.json"))["R_H1_tight_minus_loose"]["se"]
out = {"se_assumed": se, "source": "replication/results/analysis_r1.json R_H1 se"}
for alpha in (.025, .05):
    z = stats.norm.ppf(1 - alpha)
    out[f"O_H1_power_at_minus3_alpha{alpha}"] = round(float(stats.norm.cdf(3 / se - z)), 4)
    for true in (0.0, 1.0, 1.5):
        b = 3 - z * se  # TOST: equivalent iff |est| < b
        p = stats.norm.cdf((b - true) / se) - stats.norm.cdf((-b - true) / se)
        out[f"O_H2_tost_power_true{true}_alpha{alpha}"] = round(float(max(p, 0)), 4)
(ROOT / "output-register/results/power_o1.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
