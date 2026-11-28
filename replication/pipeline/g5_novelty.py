"""R1 gate G5 (novelty) and topic selection.

For every candidate brief in replication/stimuli/topic_candidates.jsonl:
  1. format: 15-45 words; domain opening ('Ask for'/'Ask to' coding+writing, 'The writer'
     therapy_like, 'Ask the model' philosophy_of_ai).
  2. lexical novelty: max word-trigram Jaccard against all 96 parent briefs < 0.2.
  3. blind same-task judge (deepseek/deepseek-v4.1-flash, a different family from the generator):
     the candidate and its 3 nearest parent briefs (TF-IDF cosine), shuffled, each labelled
     SAME or DIFFERENT task. Any SAME, or no valid answer after one retry, fails.
  4. within-set duplicates: a candidate whose trigram Jaccard with an already-kept candidate
     is >= 0.2 is dropped.
Candidates are visited in a seeded random order (SEED) and the first 24 passing per domain
are kept. Each domain's 24 topics are then split 8/8/8 across tight families C, D, E (seeded).

Outputs:
  replication/stimuli/topics_r1.jsonl         96 selected topics (topic_id, domain, brief, family)
  replication/results/g5_novelty.csv          every candidate with every check
  replication/results/g5_novelty_summary.json counts, seeds, model ids
"""
import csv, json, math, os, random, re, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "stimuli" / "topics.jsonl"
CAND = ROOT / "replication" / "stimuli" / "topic_candidates.jsonl"
TOPICS = ROOT / "replication" / "stimuli" / "topics_r1.jsonl"
RES = ROOT / "replication" / "results"
JUDGE, BASE_URL, KEY = "deepseek/deepseek-v4.1-flash", "https://api.commandcode.ai/provider/v1", "COMMANDCODE_API_KEY"
SEED, FAMILY_SEED = 20261128, 20261129
# Owner/agent review of the first selection (2026-11-28): candidates excluded for domain fit,
# with the reason. The gate does not check domain fit, so this list is the record of that review.
EXCLUDE = {
    "therapy_like_c16": "practical gardening question, no personal worry: off-domain for therapy_like",
}
PER_DOMAIN, JACC_MAX = 24, 0.2
OPENING = {"coding": r"^Ask (for|to)\b", "writing": r"^Ask (for|to)\b",
           "therapy_like": r"^The writer\b", "philosophy_of_ai": r"^Ask the model\b"}

JUDGE_PROMPT = """You check whether research prompts repeat a task. Below is a NEW brief and three
EXISTING briefs. For each existing brief, decide whether it asks for the SAME task as the new
brief: the same thing to produce or answer, even if worded differently or with different surface
details (names, numbers, language). Different tasks in the same general area are DIFFERENT.

NEW: {new}

{existing}

Return JSON only: {{"1": "SAME" or "DIFFERENT", "2": "...", "3": "..."}}"""


def load_api_key(name):
    k = os.environ.get(name)
    if k:
        return k
    env = Path.home() / ".hermes" / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.strip().startswith(name + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit(f"{name} not found")


def toks(s):
    return re.findall(r"[a-z0-9']+", s.lower())


def trigrams(s):
    t = toks(s)
    return {tuple(t[i:i + 3]) for i in range(len(t) - 2)}


def jacc(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def tfidf(docs):
    df = Counter(w for d in docs for w in set(toks(d)))
    n = len(docs)
    vecs = []
    for d in docs:
        tf = Counter(toks(d))
        v = {w: c * math.log((1 + n) / (1 + df[w])) for w, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({w: x / norm for w, x in v.items()})
    return vecs


def cos(a, b):
    return sum(x * b.get(w, 0.0) for w, x in a.items())


def judge(client, new, existing, rng):
    order = existing[:]
    rng.shuffle(order)
    block = "\n".join(f"EXISTING {i + 1}: {e['brief']}" for i, e in enumerate(order))
    prompt = JUDGE_PROMPT.format(new=new, existing=block)
    for _ in range(2):
        try:
            r = client.chat.completions.create(model=JUDGE, messages=[{"role": "user", "content": prompt}],
                                               temperature=0, max_tokens=2048)
            txt = re.sub(r"<think>.*?</think>", "", r.choices[0].message.content or "", flags=re.S)
            d = json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
            labels = [str(d[str(i + 1)]).upper() for i in range(len(order))]
            if all(l in ("SAME", "DIFFERENT") for l in labels):
                same = [order[i]["topic_id"] for i, l in enumerate(labels) if l == "SAME"]
                return same, r.model
        except Exception as e:  # noqa: BLE001
            print("judge retry:", repr(e)[:120])
            time.sleep(3)
    return None, None


def main():
    parent = [json.loads(l) for l in PARENT.open()]
    cands = [json.loads(l) for l in CAND.open()]
    ptri = [trigrams(p["brief"]) for p in parent]
    vecs = tfidf([p["brief"] for p in parent] + [c["brief"] for c in cands])
    pv, cv = vecs[:len(parent)], vecs[len(parent):]

    rows = []
    for c, v in zip(cands, cv):
        wc = len(c["brief"].split())
        jmax, jarg = max((jacc(trigrams(c["brief"]), t), p["topic_id"]) for t, p in zip(ptri, parent))
        near = sorted(range(len(parent)), key=lambda i: -cos(v, pv[i]))[:3]
        rows.append({**c, "words": wc,
                     "format_ok": 15 <= wc <= 45 and bool(re.match(OPENING[c["domain"]], c["brief"])),
                     "jacc_parent_max": round(jmax, 3), "jacc_parent_argmax": jarg,
                     "lexical_ok": jmax < JACC_MAX, "nearest3": [parent[i]["topic_id"] for i in near],
                     "_near": [parent[i] for i in near]})

    # Reuse judge verdicts from an earlier run of this script (same candidates, same judge),
    # so re-running for a selection change does not re-query the judge.
    cache = {}
    if (RES / "g5_novelty.csv").exists():
        for old in csv.DictReader((RES / "g5_novelty.csv").open()):
            if old["judge_same"] not in ("not_run", ""):
                cache[old["cand_id"]] = (json.loads(old["judge_same"]), old.get("judge_model") or JUDGE)
    for r in rows:
        if r["cand_id"] in cache:
            r["judge_same"], r["judge_model"] = cache[r["cand_id"]]
    client = OpenAI(base_url=BASE_URL, api_key=load_api_key(KEY), timeout=300)
    todo = [r for r in rows if r["format_ok"] and r["lexical_ok"] and "judge_same" not in r]

    def run(r):
        return judge(client, r["brief"], r["_near"], random.Random(f"{SEED}-{r['cand_id']}"))
    with ThreadPoolExecutor(8) as ex:
        for r, (same, mid) in zip(todo, ex.map(run, todo)):
            r["judge_same"] = same
            r["judge_model"] = mid
    judge_models = sorted({r.get("judge_model") for r in rows if r.get("judge_model")})
    for r in rows:
        r.setdefault("judge_same", "not_run")
        r["judge_ok"] = isinstance(r["judge_same"], list) and not r["judge_same"]

    rng = random.Random(SEED)
    order = rows[:]
    rng.shuffle(order)
    kept = {d: [] for d in OPENING}
    for r in order:
        r["dup_of"] = ""
        r["selected"] = False
        r["excluded"] = EXCLUDE.get(r["cand_id"], "")
        if r["excluded"]:
            continue
        if not (r["format_ok"] and r["lexical_ok"] and r["judge_ok"]):
            continue
        d = r["domain"]
        if len(kept[d]) >= PER_DOMAIN:
            continue
        dup = [k["cand_id"] for k in kept[d] if jacc(trigrams(k["brief"]), trigrams(r["brief"])) >= JACC_MAX]
        if dup:
            r["dup_of"] = dup[0]
            continue
        r["selected"] = True
        kept[d].append(r)

    short = {d: PER_DOMAIN - len(v) for d, v in kept.items() if len(v) < PER_DOMAIN}
    RES.mkdir(parents=True, exist_ok=True)
    cols = ["cand_id", "domain", "words", "format_ok", "jacc_parent_max", "jacc_parent_argmax", "lexical_ok",
            "nearest3", "judge_same", "judge_model", "judge_ok", "dup_of", "excluded", "selected", "brief"]
    with (RES / "g5_novelty.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(r.get(k)) if isinstance(r.get(k), list) else r.get(k, "")) for k in cols})

    summary = {"seed": SEED, "family_seed": FAMILY_SEED, "judge_requested": JUDGE, "judge_returned": judge_models,
               "generator_returned": sorted({c["model_returned"] for c in cands}),
               "n_candidates": Counter(r["domain"] for r in rows),
               "fail_format": Counter(r["domain"] for r in rows if not r["format_ok"]),
               "fail_lexical": Counter(r["domain"] for r in rows if r["format_ok"] and not r["lexical_ok"]),
               "fail_judge_same": Counter(r["domain"] for r in rows if isinstance(r["judge_same"], list) and r["judge_same"]),
               "judge_no_answer": Counter(r["domain"] for r in rows if r["judge_same"] is None),
               "dropped_within_set_dup": Counter(r["domain"] for r in rows if r["dup_of"]),
               "excluded_review": {k: v for k, v in EXCLUDE.items()},
               "judge_calls_reused": len(cache),
               "selected": {d: len(v) for d, v in kept.items()},
               "max_jacc_selected": max((r["jacc_parent_max"] for v in kept.values() for r in v), default=None),
               "shortfall": short, "G5_pass": not short}
    (RES / "g5_novelty_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))
    if short:
        sys.exit("G5 shortfall: generate more candidates for " + ", ".join(short))

    frng = random.Random(FAMILY_SEED)
    with TOPICS.open("w") as fh:
        for d, v in kept.items():
            fams = ["C"] * 8 + ["D"] * 8 + ["E"] * 8
            frng.shuffle(fams)
            for i, (r, f) in enumerate(zip(v, fams), 1):
                fh.write(json.dumps({"topic_id": f"r1_{d}_{i:02d}", "domain": d, "brief": r["brief"],
                                     "family": f, "cand_id": r["cand_id"]}) + "\n")
    print("wrote", TOPICS)


if __name__ == "__main__":
    main()
