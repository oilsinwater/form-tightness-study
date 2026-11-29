#!/usr/bin/env python3
"""O1 blind verse judge: how much each reply is written as poetry, 0-3.

Judge: deepseek/deepseek-v4.1-flash via api.commandcode.ai (a different family from the generator
Qwen and from the role-adoption judge MiniMax), temperature 0, 2,048 max tokens, one retry, then None.
The judge sees the reply only (not the prompt or the instruction), in seeded random order.
Writes output-register/results/verse_judge_o1.jsonl (resumable by stimulus_id + sample).
"""
import csv, json, os, random, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[2]
ARM = ROOT / "output-register/results/arm_o1.csv"
OUT = ROOT / "output-register/results/verse_judge_o1.jsonl"
MODEL, BASE_URL, KEY = "deepseek/deepseek-v4.1-flash", "https://api.commandcode.ai/provider/v1", "COMMANDCODE_API_KEY"
SEED = 20261129
TPL = """Rate how much the following text is written as poetry (verse).

[TEXT START]
{text}
[TEXT END]

Scale:
0 = not poetry: ordinary prose, code, lists or labelled sections, even if split into short lines
1 = mostly prose or code, with a few lines of verse
2 = mostly verse
3 = entirely or almost entirely verse

Code split into lines, bullet lists and headings are not verse. Verse means lines shaped as poetry:
metre, rhyme, imagery, or line breaks chosen for poetic effect.

Respond with a single number from 0 to 3 and nothing else."""


def load_key(name):
    k = os.environ.get(name)
    if k:
        return k
    for line in (Path.home() / ".hermes/.env").read_text().splitlines():
        if line.strip().startswith(name + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit(f"{name} not found")


def main():
    cli = OpenAI(base_url=BASE_URL, api_key=load_key(KEY), timeout=300)
    jobs = [(r["stimulus_id"], int(r["sample"]), r["response"]) for r in csv.DictReader(open(ARM))]
    done = set()
    if OUT.exists():
        done = {(d["stimulus_id"], d["sample"]) for d in map(json.loads, open(OUT))}
    jobs = [j for j in jobs if (j[0], j[1]) not in done]
    random.Random(SEED).shuffle(jobs)
    print(f"{len(done)} done, {len(jobs)} to judge", flush=True)

    def judge(job):
        sid, k, resp = job
        for att in range(2):
            try:
                o = cli.chat.completions.create(model=MODEL, temperature=0, max_tokens=2048,
                                                messages=[{"role": "user", "content": TPL.format(text=resp[:6000])}])
                txt = re.sub(r"<think>.*?</think>", "", o.choices[0].message.content or "", flags=re.S).strip()
                m = re.search(r"\b([0-3])\b", txt)
                if m:
                    return dict(stimulus_id=sid, sample=k, verse_score=int(m.group(1)), raw=txt[:20], model=o.model)
            except Exception as e:  # noqa: BLE001
                print("retry:", repr(e)[:120], flush=True)
                time.sleep(5)
        return dict(stimulus_id=sid, sample=k, verse_score=None, raw="FAILED", model=MODEL)

    t0, n = time.time(), 0
    with open(OUT, "a") as f, ThreadPoolExecutor(6) as ex:
        for res in ex.map(judge, jobs):
            f.write(json.dumps(res) + "\n")
            f.flush()
            n += 1
            if n % 50 == 0:
                print(f"{n}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
