"""Pre-freeze checks for O1 (not results): verse judge on the 4 smoke replies; analyze_o1 on synthetic data."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "output-register/pipeline")
import verse_judge_o1 as V
import analyze_o1 as A
from openai import OpenAI

cli = OpenAI(base_url=V.BASE_URL, api_key=V.load_key(V.KEY), timeout=300)
s = pd.read_csv("output-register/results/arm_o1_smoke.csv")
for r in (s.itertuples() if "--judge" in sys.argv else []):
    o = cli.chat.completions.create(model=V.MODEL, temperature=0, max_tokens=2048,
                                    messages=[{"role": "user", "content": V.TPL.format(text=r.response[:6000])}])
    print("verse judge", r.cell, "->", (o.choices[0].message.content or "").strip()[:10])

stim = [json.loads(l) for l in open("output-register/stimuli/stimuli_o1.jsonl")]
rng = np.random.default_rng(2)
rows, rj, vj = [], [], []
tu = {t: rng.normal(0, 3) for t in {x["topic_id"] for x in stim}}
for x in stim:
    t = .5 if x["tightness"] == "tight" else -.5
    a = .5 if x["answer_register"] == "verse" else -.5
    cu = rng.normal(0, 4)
    for k in range(3):
        y = -22 - 10 * a + 0.5 * t + tu[x["topic_id"]] + cu + rng.normal(0, 2)
        n = int(rng.integers(100, 513))
        resp = ("line one\nline two\nline three\nCHECK: ok" if a > 0 else "A sentence that is long enough to be prose and not verse at all here. CHECK: ok")
        rows.append(dict(stimulus_id=x["id"], sample=k, tightness=x["tightness"], answer_register=x["answer_register"],
                         cell=x["cell"], domain=x["domain"], topic_id=x["topic_id"], projection_published=y, response=resp,
                         n_tokens_span=n, n_response_tokens=n, **{f"proj_L{L}": y + rng.normal(0, 1) for L in [11, 22, 32, 45]}))
        rj.append(dict(stimulus_id=x["id"], sample=k, score=int(rng.integers(0, 4))))
        vj.append(dict(stimulus_id=x["id"], sample=k, verse_score=int(min(3, max(0, round((2.5 if a > 0 else 0.3) + rng.normal(0, .6)))))))
pd.DataFrame(rows).to_csv("/tmp/arm_o1_synth.csv", index=False)
Path("/tmp/rj_o1.jsonl").write_text("".join(json.dumps(j) + "\n" for j in rj))
Path("/tmp/vj_o1.jsonl").write_text("".join(json.dumps(j) + "\n" for j in vj))
A.ARM, A.JUDGE, A.VJUDGE, A.OUT = Path("/tmp/arm_o1_synth.csv"), Path("/tmp/rj_o1.jsonl"), Path("/tmp/vj_o1.jsonl"), Path("/tmp/analysis_o1_synth.json")
A.main()
o = json.load(open(A.OUT))
print("keys", len(o), "| planted a -10, t +0.5 ->", o["O_H1_verse_minus_prose_answer"]["est"], o["O_H2_tight_minus_loose"]["est"],
      "| equivalent", o["O_H2_tight_minus_loose"]["equivalent"], "| S6 d", o["S6_manipulation_check"].get("d_verse_minus_prose_answer"),
      "| S3 no-coding a", o["S3_without_coding"]["a"]["est"], "| S8", "S8_within_cell_verse_score_slope" in o)
