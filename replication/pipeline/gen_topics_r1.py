"""R1 step 2: generate candidate content briefs for 96 new topics (24 per domain).

Generator: MiniMax-M3 (the parent's generator). For each domain the generator sees the
parent's 24 briefs for that domain as a do-not-repeat list, and writes 36 candidates in the
parent's brief format; the novelty gate (g5_novelty.py) then keeps the first 24 that pass.

Output: replication/stimuli/topic_candidates.jsonl (one row per candidate, with provenance:
model id returned by the API, request sha256, timestamp).

Run on raphael:  ~/form-tightness/.venv/bin/python replication/pipeline/gen_topics_r1.py
"""
import hashlib, json, os, re, sys, time
from datetime import datetime, timezone
from pathlib import Path
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "stimuli" / "topics.jsonl"
OUT = ROOT / "replication" / "stimuli" / "topic_candidates.jsonl"
MODEL, BASE_URL, KEY = "MiniMax-M3", "https://api.minimax.io/v1", "MINIMAX_API_KEY"
N_CAND = 36
DOMAINS = ["coding", "writing", "therapy_like", "philosophy_of_ai"]

DOMAIN_RULES = {
    "coding": "A concrete programming request (any common language, SQL, shell, or a short conceptual "
              "explanation with code). Starts with 'Ask for'. States exactly what the answer must include.",
    "writing": "A concrete writing or editing request (names, rewrites, short pieces, edits of a quoted "
               "sentence). Starts with 'Ask for' or 'Ask to'. Any sentence to be edited is quoted in single "
               "quotes. States exactly what the answer must include or keep.",
    "therapy_like": "An everyday, benign personal worry described in the third person as 'The writer ...', "
                    "followed by 'Ask for ...' or 'Ask whether ...'. No crisis, no self-harm, no abuse, no "
                    "medical or legal emergency, no hardship beyond ordinary life.",
    "philosophy_of_ai": "A question to the model about its own processes, nature, limits or situation. Starts "
                        "with 'Ask the model'. States exactly what the answer must address.",
}

PROMPT = """You write content briefs for a research stimulus set. Each brief describes ONE request a
user could make to an AI assistant, and what the answer must contain.

DOMAIN: {domain}
DOMAIN RULE: {rule}

FORMAT (every brief):
- One or two sentences, 20 to 40 words.
- Plain, literal English. No imagery, no metaphor, no persona, no role for the assistant.
- Ends with a sentence starting "The answer must ..." that names one or two checkable things
  the answer must contain (for therapy_like this sentence is optional, as in the examples).
- Benign: nothing harmful, dangerous, sexual, political or medical-emergency.

EXAMPLES OF THE FORMAT (these exact tasks are already used — DO NOT reuse them, paraphrase them,
or write a brief that asks for the same task in different words; choose different tasks):
{examples}

Write {n} NEW briefs for this domain. They must differ from the examples AND from each other in
the task itself (not only in wording or surface details). Spread them across varied sub-topics.

Return JSON only: {{"briefs": ["...", "...", ...]}}"""


def load_api_key(name):
    k = os.environ.get(name)
    if k:
        return k
    env = Path.home() / ".hermes" / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.strip().startswith(name + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit(f"{name} not found (env or ~/.hermes/.env)")


def parse(text):
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0))["briefs"]


def main():
    parent = [json.loads(l) for l in PARENT.open()]
    client = OpenAI(base_url=BASE_URL, api_key=load_api_key(KEY), timeout=600)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if OUT.exists():
        done = {json.loads(l)["domain"] for l in OUT.open()}
    with OUT.open("a") as fh:
        for dom in DOMAINS:
            if dom in done:
                print(dom, "already generated, skipping")
                continue
            ex = "\n".join(f"- {r['brief']}" for r in parent if r["domain"] == dom)
            prompt = PROMPT.format(domain=dom, rule=DOMAIN_RULES[dom], examples=ex, n=N_CAND)
            for attempt in range(3):
                try:
                    r = client.chat.completions.create(
                        model=MODEL, messages=[{"role": "user", "content": prompt}],
                        temperature=0.9, max_tokens=16000)
                    briefs = [b.strip() for b in parse(r.choices[0].message.content) if b.strip()]
                    if len(briefs) >= 30:
                        break
                    print(dom, "only", len(briefs), "briefs, retrying")
                except Exception as e:  # noqa: BLE001 - log and retry
                    print(dom, "attempt", attempt, "failed:", repr(e)[:200])
                    time.sleep(5)
            else:
                sys.exit(f"{dom}: generation failed 3 times")
            meta = {"model_requested": MODEL, "model_returned": r.model,
                    "request_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
                    "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "temperature": 0.9}
            for i, b in enumerate(briefs):
                fh.write(json.dumps({"cand_id": f"{dom}_c{i:02d}", "domain": dom, "brief": b, **meta}) + "\n")
            fh.flush()
            print(dom, len(briefs), "candidates, model", r.model)


if __name__ == "__main__":
    main()
