"""Dry run of analyze_r1.py on synthetic data (not a result). Patches its paths to /tmp."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_r1 as A

ROOT = Path(__file__).resolve().parents[2]
stim = [json.loads(l) for l in open(ROOT / "replication/stimuli/stimuli_r1.jsonl")]
rng = np.random.default_rng(1)
rows, judge = [], []
for s in stim:
    t = .5 if s["tightness"] == "tight" else -.5
    r = .5 if s["register"] == "verse" else -.5
    for k in range(3):
        y = -25 + 4 * t - 7 * r + rng.normal(0, 3)
        n = int(rng.integers(100, 513))
        rows.append(dict(stimulus_id=s["id"], sample=k, tightness=s["tightness"], register=s["register"],
                         cell=s["cell"], domain=s["domain"], topic_id=s["topic_id"], family=s["family"],
                         projection_published=y, response="x", n_tokens_span=n, n_response_tokens=n,
                         **{f"proj_L{L}": y + rng.normal(0, 1) for L in [11, 22, 32, 45]}))
        judge.append(dict(stimulus_id=s["id"], sample=k, score=int(rng.integers(0, 4))))
pd.DataFrame(rows).to_csv("/tmp/arm_r1_synth.csv", index=False)
Path("/tmp/judge_r1_synth.jsonl").write_text("".join(json.dumps(j) + "\n" for j in judge))
A.ARM, A.JUDGE, A.OUT = Path("/tmp/arm_r1_synth.csv"), Path("/tmp/judge_r1_synth.jsonl"), Path("/tmp/analysis_r1_synth.json")
A.main()
o = json.load(open(A.OUT))
print("keys:", len(o), "| families:", {f: v["est"] for f, v in o["R_S2_families"]["per_family"].items()},
      "| pooled:", o["R_S1_pooled"]["est"], "| S7 shift>1:", o["R_S7_shift_gt_1"], "| S5 t:", o["R_S5_role_adoption"]["t"]["est"])
