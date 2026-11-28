"""Exploratory (not preregistered): parent Arm 1 tight - loose by the tight stimulus's constraint
variant (A strict triadic, B pressure-cooker, C domain-adapted), recovered from the pool via cand_id.
A and B ask for a verse answer; C does not. Tight items are compared with the loose items of the
same topic and register. Writes replication/results/exploratory_parent_variant.json."""
import json
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[2]
var = {}
for p in ["stimuli/pool.jsonl", "stimuli/v2/pool.jsonl", "stimuli/v1/pool.jsonl"]:
    if (root / p).exists():
        for l in open(root / p):
            if l.strip():
                r = json.loads(l)
                var.setdefault(r["cand_id"], r.get("variant"))
stim = pd.DataFrame([json.loads(l) for l in open(root / "stimuli/stimuli.jsonl")])
stim["variant"] = stim.cand_id.map(var)
a = pd.read_csv(root / "results/arm_1_observation.csv").dropna(subset=["projection_published"])
a = a.merge(stim[["id", "variant"]], left_on="stimulus_id", right_on="id")
loose = a[a.tightness == "loose"].groupby(["topic_id", "register"]).projection_published.mean().rename("loose_mean")
t = a[a.tightness == "tight"].join(loose, on=["topic_id", "register"])
t["gap"] = t.projection_published - t.loose_mean
out = {"label": "exploratory, not preregistered",
       "tight_variant_counts": stim[stim.tightness == "tight"].groupby(["register", "variant"]).size().to_dict(),
       "tight_minus_loose_by_variant_register": {f"{v}/{g}": {"gap": round(x.gap.mean(), 2), "n": len(x)}
                                                 for (v, g), x in t.groupby(["variant", "register"])},
       "tight_resp_tokens_by_variant": t.groupby("variant").n_response_tokens.mean().round(1).to_dict()}
out = {k: ({str(kk): vv for kk, vv in v.items()} if isinstance(v, dict) else v) for k, v in out.items()}
(root / "replication/results/exploratory_parent_variant.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
