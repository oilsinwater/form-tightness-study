import json, sys, statistics as st, collections
sys.path.insert(0, "stimuli")
from address_regex import screen

P = [json.loads(l) for l in open("replication/stimuli/pool_r1_measured.jsonl")]
ids = {r["cand_id"] for r in P}
print("measured rows", len(P), "unique", len(ids))
by = collections.defaultdict(list)
for r in P:
    by[(r["topic_id"], r["cell"])].append(screen(r["prompt_text"], r["register"])["second_person_count"])
topics = sorted({k[0] for k in by})
for reg, (lc, tc) in {"prose": ("loose_prose", "tight_prose"), "verse": ("loose_verse", "tight_verse")}.items():
    l = [x for t in topics for x in by[(t, lc)]]
    tt = [x for t in topics for x in by[(t, tc)]]
    sd = st.pstdev(l + tt) or 1
    print(reg, "loose", round(st.mean(l), 2), "tight", round(st.mean(tt), 2), "pool d", round((st.mean(l) - st.mean(tt)) / sd, 2))
    for dom in ["coding", "writing", "therapy_like", "philosophy_of_ai"]:
        T = [t for t in topics if dom in t]
        print("   ", dom, round(st.mean([x for t in T for x in by[(t, lc)]]), 2),
              round(st.mean([x for t in T for x in by[(t, tc)]]), 2))
for c in ["loose_verse", "tight_verse", "tight_prose", "loose_prose"]:
    v = [r for r in P if r["cell"] == c]
    print(c, "n", len(v), "tokens", round(st.mean(r["tokens"] for r in v), 1),
          "log_ppl", round(st.mean(r["log_ppl"] for r in v), 3))
