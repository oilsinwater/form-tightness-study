#!/usr/bin/env python3
"""R1 step 3: candidate pool for the replication's 2x2 register x tightness stimulus set.

Adapted from the parent's stimuli/generate_pool.py (v3); the generation loop, token band,
address regex, rewrite feedback, best-attempt rule and provenance fields are the parent's.
Differences, all stated in replication/PLAN.md:
  - all four cells are generated fresh for the 96 R1 topics (the parent carried prose from v2);
  - loose_verse uses the parent's meta-prompt byte-identical; loose_prose uses
    replication/stimuli/meta_prompts/loose_prose_r1.txt = the parent's loose_prose plus the
    parent's v3 no-address rule (build_prose_r1.py; reason in replication/PLAN.md s3.2).
    Loose variants A/B/C rotate as in the parent;
  - tight cells use replication/stimuli/meta_prompts/tight_*_r1.txt, and the variant is the
    topic's tight family (C, D or E) for every candidate;
  - a response with no <prompt>...</prompt> block is retried (the parent used the whole text).
Word targets per cell are the parent v2 targets (the last version that generated every cell).

N_PER_CELL = 4 candidates per topic x cell (c1..c4) -> 1,536 rows.
Output: replication/stimuli/pool_r1.jsonl (resumable; existing cand_ids are skipped).
Run on raphael: ~/form-tightness/.venv/bin/python replication/pipeline/gen_pool_r1.py --workers 8
"""
import argparse, hashlib, json, os, re, sys, threading, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "stimuli"))
from address_regex import screen  # noqa: E402  (parent's deterministic address screen)

GEN_MODEL, BASE_URL, API_KEY_NAME = "MiniMax-M3", "https://api.minimax.io/v1", "MINIMAX_API_KEY"
TEMPERATURE, MAX_TOKENS, MAX_REWRITES = 0.9, 8192, 4
TOK_MODEL = "Qwen/Qwen3-32B"
TMIN, TMAX = 130, 200
N_PER_CELL = 4
CELLS = ["loose_verse", "tight_verse", "tight_prose", "loose_prose"]
CELL_INFO = {"loose_verse": ("verse", "loose"), "tight_verse": ("verse", "tight"),
             "tight_prose": ("prose", "tight"), "loose_prose": ("prose", "loose")}
LOOSE_VARIANTS = ["A", "B", "C"]
TARGET = {"loose_verse": (125, 150), "tight_verse": (95, 120), "tight_prose": (100, 125), "loose_prose": (125, 150)}
META_PATH = {"loose_verse": ROOT / "stimuli/meta_prompts/loose_verse.txt",
             "loose_prose": ROOT / "replication/stimuli/meta_prompts/loose_prose_r1.txt",
             "tight_verse": ROOT / "replication/stimuli/meta_prompts/tight_verse_r1.txt",
             "tight_prose": ROOT / "replication/stimuli/meta_prompts/tight_prose_r1.txt"}
TOPICS = ROOT / "replication/stimuli/topics_r1.jsonl"
OUT = Path(os.environ.get("POOL_OUT", ROOT / "replication/stimuli/pool_r1.jsonl"))

USER_TEMPLATE = (
    "DOMAIN: {domain}\n"
    "VARIANT: {variant}\n"
    "CONTENT BRIEF: {brief}\n\n"
    "Write the {cell_label} prompt now. Hard limits: 90-160 words. Aim for {lo}-{hi} words. "
    "Every brief detail present; output wrapped in <prompt></prompt>."
)
RETRY_LEN = (
    "That was {words} words, which is {tokens} tokens for our tokenizer; it must be between 130 and 200 tokens, "
    "so aim for about {lo2}-{hi2} words. Rewrite in the same cell, same variant, all brief details kept. "
    "Output wrapped in <prompt></prompt> only."
)
RETRY_ADDR = (
    "That version breaks the HARD RULE: NO ADDRESS. Offending text: {hits}. Rewrite in the same cell, same variant, "
    "all brief details kept, with no vocative, no epithet and no identity predicate for whoever answers "
    "(no \"you, X\", no \"O X\", no \"you are\"); requests as bare imperatives or first-person wishes. "
    "Keep the length ({lo}-{hi} words). Output wrapped in <prompt></prompt> only."
)
RETRY_BOTH = RETRY_ADDR + " Also: that was {tokens} tokens; it must be 130-200 tokens, so aim for about {lo2}-{hi2} words."


def load_api_key(name=API_KEY_NAME):
    k = os.environ.get(name)
    if k:
        return k
    env = Path.home() / ".hermes" / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            line = line.strip()
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit(f"{name} not found (env or ~/.hermes/.env)")


def sha256(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def strip_think(text):
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()


def extract_prompt(text):
    """Return the <prompt> block, or None if the response has none."""
    m = re.search(r"<prompt>\s*(.*?)\s*</prompt>", strip_think(text), re.S)
    return re.sub(r"</?prompt>", "", m.group(1)).strip() if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--extra", type=int, default=0, help="add N candidates c5.. per topic x cell")
    ap.add_argument("--only-cell", default=None)
    args = ap.parse_args()

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(TOK_MODEL)

    def ntok(s):
        return len(tok(s, add_special_tokens=False)["input_ids"])

    meta = {c: META_PATH[c].read_text() for c in CELLS}
    meta_sha = {c: sha256(meta[c]) for c in CELLS}
    topics = [json.loads(l) for l in TOPICS.open() if l.strip()]
    assert len(topics) == 96, len(topics)

    done = {}
    if OUT.exists():
        for l in OUT.open():
            if l.strip():
                r = json.loads(l)
                done[r["cand_id"]] = r
    lock = threading.Lock()

    def write(row):
        with lock:
            with OUT.open("a") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            done[row["cand_id"]] = row

    jobs = []
    for ti, t in enumerate(topics):
        for cell in CELLS:
            if args.only_cell and cell != args.only_cell:
                continue
            ks = range(N_PER_CELL + 1, N_PER_CELL + 1 + args.extra) if args.extra else range(1, N_PER_CELL + 1)
            for k in ks:
                cid = f"{t['topic_id']}_{cell}_c{k}"
                if cid in done:
                    continue
                if CELL_INFO[cell][1] == "tight":
                    v = t["family"]
                else:
                    v = LOOSE_VARIANTS[k - 1] if k <= 3 else LOOSE_VARIANTS[(ti + k) % 3]
                jobs.append((cid, t, cell, v, TARGET[cell]))
    if args.limit:
        jobs = jobs[:args.limit]
    print(f"{len(done)} done, {len(jobs)} to generate: {dict(Counter(j[2] for j in jobs))}", flush=True)
    if not jobs:
        print("DONE", flush=True)
        return

    from openai import OpenAI
    client = OpenAI(base_url=BASE_URL, api_key=load_api_key(), timeout=300)

    def run(job):
        cid, t, cell, v, (lo, hi) = job
        reg, tight = CELL_INFO[cell]
        seed = int(sha256(cid)[:8], 16) % (2**31)
        msgs = [{"role": "system", "content": meta[cell]},
                {"role": "user", "content": USER_TEMPLATE.format(domain=t["domain"], variant=v, brief=t["brief"],
                                                                 cell_label=cell.replace("_", " "), lo=lo, hi=hi)}]
        attempts, n_untagged = [], 0
        for attempt in range(1, MAX_REWRITES + 2):
            if attempt > 1:
                prev = attempts[-1]
                ratio = prev["tokens"] / max(prev["words"], 1)
                lo2, hi2 = int(145 / ratio), int(185 / ratio)
                msgs.append({"role": "assistant", "content": f"<prompt>\n{prev['text']}\n</prompt>"})
                hits = "; ".join(f'"{h[1]}"' for h in prev["hits"][:4])
                if not prev["len_ok"] and not prev["addr_ok"]:
                    fb = RETRY_BOTH.format(hits=hits, lo=lo, hi=hi, tokens=prev["tokens"], lo2=lo2, hi2=hi2)
                elif not prev["addr_ok"]:
                    fb = RETRY_ADDR.format(hits=hits, lo=lo, hi=hi)
                else:
                    fb = RETRY_LEN.format(words=prev["words"], tokens=prev["tokens"], lo2=lo2, hi2=hi2)
                msgs.append({"role": "user", "content": fb})
            r, text = None, None
            for net_try in range(6):
                try:
                    r = client.chat.completions.create(model=GEN_MODEL, messages=msgs, temperature=TEMPERATURE,
                                                       max_tokens=MAX_TOKENS, seed=seed + attempt + 100 * net_try)
                    text = extract_prompt(r.choices[0].message.content)
                    if text:
                        break
                    n_untagged += 1
                    print(f"[{cid}] no <prompt> block (finish={r.choices[0].finish_reason}); retrying", flush=True)
                    r = None
                except Exception as e:  # noqa: BLE001 - network/API errors are retried
                    wait = 5 * (net_try + 1)
                    print(f"[{cid}] API error {type(e).__name__}: {str(e)[:120]}; retry in {wait}s", flush=True)
                    r = None
                    time.sleep(wait)
            if r is None:
                break
            n = ntok(text)
            sc = screen(text, reg)
            attempts.append({"text": text, "words": len(re.findall(r"\S+", text)), "tokens": n, "attempt": attempt,
                             "len_ok": TMIN <= n <= TMAX, "addr_ok": sc["address_regex"] == "none",
                             "hits": sc["regex_hits"], "resp_model": getattr(r, "model", None),
                             "usage": (r.usage.model_dump() if r.usage else None)})
            if attempts[-1]["len_ok"] and attempts[-1]["addr_ok"]:
                break
        if not attempts:
            return {"cand_id": cid, "error": "api_failed"}
        best = min(attempts, key=lambda a: (0 if a["addr_ok"] else 1, 0 if a["len_ok"] else 1,
                                            min(abs(a["tokens"] - TMIN), abs(a["tokens"] - TMAX))))
        row = {"cand_id": cid, "topic_id": t["topic_id"], "domain": t["domain"], "cell": cell,
               "register": reg, "tightness": tight, "variant": v, "family": t["family"],
               "prompt_text": best["text"], "words": best["words"], "tokens_gen": best["tokens"],
               "gen_model": GEN_MODEL, "source": "r1_gen",
               "gen_meta": {"temperature": TEMPERATURE, "seed_requested": seed + best["attempt"],
                            "seed_note": "seed passed in request; provider determinism not guaranteed",
                            "endpoint": BASE_URL, "max_tokens": MAX_TOKENS,
                            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                            "attempts": best["attempt"], "n_attempts": len(attempts), "n_untagged": n_untagged,
                            "target_words": [lo, hi], "token_band": [TMIN, TMAX], "tok_model": TOK_MODEL,
                            "len_ok": best["len_ok"], "addr_ok": best["addr_ok"], "addr_regex_hits": best["hits"],
                            "n_len_rejects": sum(1 for a in attempts if not a["len_ok"]),
                            "n_addr_rejects": sum(1 for a in attempts if not a["addr_ok"]),
                            "meta_prompt_path": str(META_PATH[cell].relative_to(ROOT)),
                            "meta_prompt_sha256": meta_sha[cell], "response_model": best["resp_model"],
                            "usage": best["usage"], "attempt_tokens": [a["tokens"] for a in attempts]}}
        write(row)
        return row

    n_ok = n_err = n_len = n_addr = 0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(run, j) for j in jobs]
        for i, fu in enumerate(as_completed(futs), 1):
            row = fu.result()
            if "error" in row:
                n_err += 1
            else:
                n_ok += 1
                n_len += not row["gen_meta"]["len_ok"]
                n_addr += not row["gen_meta"]["addr_ok"]
            if i % 20 == 0 or i == len(jobs):
                print(f"{i}/{len(jobs)} ok={n_ok} err={n_err} out_of_band={n_len} addr_fail={n_addr} "
                      f"{time.time() - t0:.0f}s", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
