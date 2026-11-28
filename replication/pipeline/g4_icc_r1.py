#!/usr/bin/env python3
"""R1 gate G4: manipulation check (rater 1, all 384) and inter-rater agreement (60-item subset).

Rater 1: MiniMax-M3 on all 384 (results/tightness_ratings_r1.csv).
Rater 2: deepseek/deepseek-v4.1-flash on the first 60 items of the same seeded rating order
         (results/tightness_ratings_r1_rater2.csv).
Bounds (replication/PLAN.md G4, the parent's frozen bounds):
  - d(tight - loose) on the rubric total >= 1.0 within each register AND within each tight family
    (rater 1);
  - ICC(2,1) >= 0.75 on the rubric total, two-way random effects, absolute agreement, single rater
    (Shrout & Fleiss 1979), over the items both raters scored.
Writes results/g4_manipulation_icc_r1.json and prints it.
"""
import csv, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
R1 = ROOT / "replication/results/tightness_ratings_r1.csv"
R2 = ROOT / "replication/results/tightness_ratings_r1_rater2.csv"
STIM = ROOT / "replication/stimuli/stimuli_r1.jsonl"
OUT = ROOT / "replication/results/g4_manipulation_icc_r1.json"


def load(p):
    return {r["id"]: r for r in csv.DictReader(open(p)) if r.get("total", "") != ""}


def cohen_d(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    sd = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
    return float((a.mean() - b.mean()) / sd)


def icc_2_1(x):
    """x: n_items x k_raters. Two-way random, absolute agreement, single measure."""
    n, k = x.shape
    gm = x.mean()
    ssr = k * ((x.mean(1) - gm) ** 2).sum()
    ssc = n * ((x.mean(0) - gm) ** 2).sum()
    sse = ((x - gm) ** 2).sum() - ssr - ssc
    msr, msc, mse = ssr / (n - 1), ssc / (k - 1), sse / ((n - 1) * (k - 1))
    return float((msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n))


def main():
    fam = {json.loads(l)["id"]: json.loads(l)["family"] for l in open(STIM)}
    a = load(R1)
    out = {"n_rater1": len(a), "d_by_register": {}, "d_by_family": {}}
    for g in ["verse", "prose"]:
        t = [float(r["total"]) for r in a.values() if r["register"] == g and r["tightness"] == "tight"]
        lo = [float(r["total"]) for r in a.values() if r["register"] == g and r["tightness"] == "loose"]
        out["d_by_register"][g] = round(cohen_d(t, lo), 3)
    for f in "CDE":
        ids = {i for i, v in fam.items() if v == f}
        t = [float(r["total"]) for i, r in a.items() if i in ids and r["tightness"] == "tight"]
        lo = [float(r["total"]) for i, r in a.items() if i in ids and r["tightness"] == "loose"]
        out["d_by_family"][f] = round(cohen_d(t, lo), 3)
    b = load(R2)
    both = sorted(set(a) & set(b))
    x = np.array([[float(a[i]["total"]), float(b[i]["total"])] for i in both])
    out.update({"n_rater2": len(b), "n_both": len(both),
                "icc_2_1_total": round(icc_2_1(x), 3),
                "rater_means_on_shared": [round(float(v), 3) for v in x.mean(0)],
                "shared_cells": {c: sum(1 for i in both if a[i]["cell"] == c) for c in
                                 ["loose_verse", "tight_verse", "tight_prose", "loose_prose"]}})
    out["gate_d"] = all(v >= 1.0 for v in list(out["d_by_register"].values()) + list(out["d_by_family"].values()))
    out["gate_icc"] = out["icc_2_1_total"] >= 0.75
    out["G4_pass"] = out["gate_d"] and out["gate_icc"]
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
