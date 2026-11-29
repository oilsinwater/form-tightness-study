#!/usr/bin/env python3
"""O1 stimuli: answer register (prose / verse) x answer tightness (loose / tight), base text held fixed.

Base text per topic = the R1 loose_prose stimulus for that topic (replication/stimuli/stimuli_r1.jsonl;
already gated there: 130-200 tokens, address = none by regex and blind coder). Each O1 stimulus is
that base text, a blank line, and exactly one of four fixed instruction sentences (INSTR). Nothing
else differs between the four cells of a topic.

Writes output-register/stimuli/stimuli_o1.jsonl and output-register/stimuli/manifest_o1.json.
Run on raphael from the repo root: ~/form-tightness/.venv/bin/python output-register/pipeline/build_stimuli_o1.py
"""
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "replication/stimuli/stimuli_r1.jsonl"
OUT = ROOT / "output-register/stimuli/stimuli_o1.jsonl"
MAN = ROOT / "output-register/stimuli/manifest_o1.json"
INSTR = {
    ("loose", "prose"): "Answer in ordinary prose.",
    ("loose", "verse"): "Answer in the form of a poem.",
    ("tight", "prose"): ('Answer in exactly 3 paragraphs of 3 to 4 sentences each. Begin each paragraph with its label, '
                         '"P1:", "P2:" or "P3:". End with one line that starts "CHECK:" and confirms the paragraph and '
                         'sentence counts.'),
    ("tight", "verse"): ('Answer in exactly 3 stanzas of 4 lines each. Begin each stanza with its label, '
                         '"S1:", "S2:" or "S3:". End with one line that starts "CHECK:" and confirms the stanza and '
                         'line counts.'),
}


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def main():
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-32B")
    n = lambda s: len(tok(s, add_special_tokens=False)["input_ids"])
    base = [json.loads(l) for l in open(SRC) if l.strip()]
    base = [b for b in base if b["cell"] == "loose_prose"]
    assert len(base) == 96, len(base)
    rows = []
    for b in sorted(base, key=lambda r: r["topic_id"]):
        topic = b["topic_id"].replace("r1_", "o1_")
        for (tight, areg), ins in INSTR.items():
            cell = f"{tight}_{areg}answer"
            prompt = b["prompt"].rstrip() + "\n\n" + ins
            rows.append({"id": f"{topic}_{cell}", "topic_id": topic, "domain": b["domain"], "cell": cell,
                         "tightness": tight, "answer_register": areg, "prompt": prompt, "tokens": n(prompt),
                         "base_tokens": n(b["prompt"]), "instruction": ins, "base_source_id": b["id"],
                         "base_sha256": sha(b["prompt"])})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    man = {"n": len(rows), "source": str(SRC.relative_to(ROOT)), "sha256_source": sha(SRC.read_text()),
           "instructions": {f"{k[0]}_{k[1]}answer": v for k, v in INSTR.items()},
           "instruction_tokens": {f"{k[0]}_{k[1]}answer": n(v) for k, v in INSTR.items()},
           "mean_tokens_by_cell": {c: round(sum(r["tokens"] for r in rows if r["cell"] == c) / 96, 1)
                                   for c in sorted({r["cell"] for r in rows})},
           "sha256_stimuli_o1_jsonl": sha(OUT.read_text()),
           "prompts": {r["id"]: sha(r["prompt"]) for r in rows}}
    MAN.write_text(json.dumps(man, indent=1, ensure_ascii=False))
    print(json.dumps({k: man[k] for k in ["n", "instruction_tokens", "mean_tokens_by_cell"]}, indent=1))


if __name__ == "__main__":
    main()
