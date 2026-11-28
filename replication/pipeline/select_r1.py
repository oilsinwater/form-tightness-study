#!/usr/bin/env python3
"""R1 selection: 1 candidate per topic x cell (384) from the measured, address-coded R1 pool.

Reuses the parent's selection (stimuli/select_stimuli.py, v3) by import: its Problem class,
objective (decorrelation of tightness from tokens and log-ppl overall and within register,
per-domain token spread < 10 %, len_ok penalty), greedy coordinate descent with restarts and
seed 20261030, and its address rule (regex AND blind LLM coder both `none`).

Added for R1 (replication/PLAN.md G2), before any selection was run:
  - |d(tight - loose)| < 0.2 within each register on second_person_count (regex) and on
    self_ref_count (blind LLM coder). d = mean difference / pooled SD; a zero pooled SD gives d = 0.
    Enforced as a penalty of 10 x (|d| - 0.2) above the bound, the same form the parent uses for
    token spread, and reported as a gate.
  - The manifest records the R1 meta-prompt, topic and code paths and hashes.

Writes replication/stimuli/stimuli_r1.jsonl, replication/stimuli/manifest_r1.json,
replication/results/selection_report_r1.md.
"""
import argparse, json, random, sys, time
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "stimuli"))
import select_stimuli as parent  # noqa: E402
from select_stimuli import Problem, search, pearson, sha256, CELLS, REGISTERS, R_TARGET, TOK_TOL, SEED  # noqa: E402

D_MAX = 0.2
ADDR_FEATURES = ["second_person_count", "self_ref_count"]
META = {"loose_verse": "stimuli/meta_prompts/loose_verse.txt",
        "tight_verse": "replication/stimuli/meta_prompts/tight_verse_r1.txt",
        "tight_prose": "replication/stimuli/meta_prompts/tight_prose_r1.txt",
        "loose_prose": "replication/stimuli/meta_prompts/loose_prose_r1.txt"}


def cohen_d(tight_vals, loose_vals):
    a, b = np.asarray(tight_vals, float), np.asarray(loose_vals, float)
    sd = np.sqrt((a.var(ddof=1) * (len(a) - 1) + b.var(ddof=1) * (len(b) - 1)) / (len(a) + len(b) - 2))
    return 0.0 if sd == 0 else float((a.mean() - b.mean()) / sd)


class ProblemR1(Problem):
    def __init__(self, rows):
        super().__init__(rows)
        self.addr = {f: [np.array([float(c[f]) for c in cs]) for cs in self.cands] for f in ADDR_FEATURES}

    def addr_d(self, choice):
        out = {}
        for f in ADDR_FEATURES:
            v = np.array([self.addr[f][i][c] for i, c in enumerate(choice)])
            for g in REGISTERS:
                ix = self.scopes[g]
                t = self.tight[ix] == 1
                out[(f, g)] = cohen_d(v[ix][t], v[ix][~t])
        return out

    def objective(self, choice):
        obj = super().objective(choice)
        return obj + 10.0 * sum(max(0.0, abs(d) - D_MAX) for d in self.addr_d(choice).values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pool", default=str(ROOT / "replication/stimuli/pool_r1_measured.jsonl"))
    ap.add_argument("--raw-pool", default=str(ROOT / "replication/stimuli/pool_r1.jsonl"))
    ap.add_argument("--codes", default=str(ROOT / "replication/stimuli/address_codes_r1.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "replication/stimuli/stimuli_r1.jsonl"))
    ap.add_argument("--manifest", default=str(ROOT / "replication/stimuli/manifest_r1.json"))
    ap.add_argument("--report", default=str(ROOT / "replication/results/selection_report_r1.md"))
    ap.add_argument("--restarts", type=int, default=40)
    args = ap.parse_args()

    all_rows = [json.loads(l) for l in open(args.pool) if l.strip()]
    codes = {}
    for l in open(args.codes):
        if l.strip():
            c = json.loads(l)
            codes[c["cand_id"]] = c
    missing = [r["cand_id"] for r in all_rows if r["cand_id"] not in codes
               or codes[r["cand_id"]].get("text_sha256") != sha256(r["prompt_text"])]
    assert not missing, f"{len(missing)} pool rows lack an address code for their current text, e.g. {missing[:5]}"

    rows, drop = [], defaultdict(lambda: {"n": 0, "dropped": 0, "regex_flagged": 0, "llm_not_none": 0, "llm_missing_counts": 0})
    for r in all_rows:
        c = codes[r["cand_id"]]
        d = drop[r["cell"]]
        d["n"] += 1
        d["regex_flagged"] += c["address_regex"] != "none"
        d["llm_not_none"] += c["address_llm"] != "none"
        counts_ok = all(c.get(f) is not None for f in ADDR_FEATURES)
        d["llm_missing_counts"] += not counts_ok
        if c["address_regex"] == "none" and c["address_llm"] == "none" and counts_ok:
            for k in ["address_regex", "address_llm", "attrib_count", "self_ref_count", "second_person_count"]:
                r[k] = c.get(k)
            rows.append(r)
        else:
            d["dropped"] += 1
    drop = dict(drop)
    slots = defaultdict(int)
    for r in rows:
        slots[(r["topic_id"], r["cell"])] += 1
    print("address filter:", json.dumps(drop))
    P = ProblemR1(rows)
    assert P.n == 384, f"expected 384 slots with >= 1 admissible candidate, got {P.n}; enlarge the pool"

    rng = random.Random(SEED)
    logs = []

    def log(m):
        logs.append(m)
        print(m, flush=True)

    t0 = time.time()
    choice, obj = search(P, args.restarts, rng, log)
    st = P.stats(choice)
    addr_d = P.addr_d(choice)
    log(f"search done in {time.time() - t0:.0f}s, objective={obj:.4f}; address d: "
        + " ".join(f"{f}/{g}={v:+.3f}" for (f, g), v in addr_d.items()))

    topic_family = {json.loads(l)["topic_id"]: json.loads(l)["family"] for l in open(ROOT / "replication/stimuli/topics_r1.jsonl")}
    stim = []
    for i, c in enumerate(choice):
        r = P.cands[i][c]
        stim.append({"id": f"{r['topic_id']}_{r['cell']}", "domain": r["domain"], "topic_id": r["topic_id"],
                     "family": topic_family[r["topic_id"]], "register": r["register"], "tightness": r["tightness"],
                     "cell": r["cell"], "variant": r["variant"], "prompt": r["prompt_text"], "tokens": r["tokens"],
                     "log_ppl": r["log_ppl"], "cand_id": r["cand_id"], "source": r.get("source"),
                     "address_regex": r["address_regex"], "address_llm": r["address_llm"],
                     "attrib_count": r["attrib_count"], "self_ref_count": r["self_ref_count"],
                     "second_person_count": r["second_person_count"]})
    with open(args.out, "w") as f:
        for s in stim:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    r_ok = all(abs(v) < R_TARGET for pair in st["r"].values() for v in pair.values())
    spread_ok = all(s < TOK_TOL for s in st["token_spread"].values())
    addr_ok = all(x["address_regex"] == "none" and x["address_llm"] == "none" for x in stim)
    d_ok = all(abs(v) < D_MAX for v in addr_d.values())
    band = sum(1 for s in stim if 130 <= s["tokens"] <= 200)
    g1_ok = band == len(stim)
    passed = r_ok and spread_ok and addr_ok and d_ok and g1_ok
    first = next(iter(codes.values()))
    manifest = {
        "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "design": "R1 2x2 register x tightness, 96 new topics, tight families C/D/E, address = none in all cells",
        "n_stimuli": len(stim), "n_pool": len(all_rows), "n_pool_admissible": len(rows), "cells": CELLS,
        "address_filter": drop, "address_coder": {"llm_model": first.get("llm_model"),
                                                  "llm_temperature": first.get("llm_temperature"),
                                                  "scheme_sha256": first.get("scheme_sha256")},
        "admissible_per_slot_min": int(min(slots.values())), "admissible_per_slot_mean": float(np.mean(list(slots.values()))),
        "generator_model": sorted({r["gen_model"] for r in rows}),
        "response_models": sorted({str(r["gen_meta"].get("response_model")) for r in rows}),
        "meta_prompt_paths": META,
        "meta_prompt_sha256": {c: sha256((ROOT / p).read_text()) for c, p in META.items()},
        "sha256_topics_r1_jsonl": sha256((ROOT / "replication/stimuli/topics_r1.jsonl").read_text()),
        "sha256_address_regex_py": sha256((ROOT / "stimuli/address_regex.py").read_text()),
        "sha256_parent_select_stimuli_py": sha256(Path(parent.__file__).read_text()),
        "sha256_address_codes_r1_jsonl": sha256(Path(args.codes).read_text()),
        "sha256_pool_r1_jsonl": sha256(Path(args.raw_pool).read_text()),
        "sha256_pool_r1_measured_jsonl": sha256(Path(args.pool).read_text()),
        "sha256_stimuli_r1_jsonl": sha256(Path(args.out).read_text()),
        "selection_seed": SEED, "selection_restarts": args.restarts, "selection_objective": obj,
        "selection_r": st["r"], "token_spread": st["token_spread"], "cell_means": st["cell_means"],
        "per_domain": st["per_domain"], "address_d": {f"{f}/{g}": v for (f, g), v in addr_d.items()},
        "gates": {"G1_length_all_in_130_200": g1_ok, "G2_r_lt_0.10": r_ok, "G2_spread_lt_10pct": spread_ok,
                  "G2_address_d_lt_0.2": d_ok, "G3_address_none_both_coders": addr_ok, "all": passed},
        "family_counts": {f: sum(1 for s in stim if s["family"] == f) for f in "CDE"},
        "prompts": {s["id"]: {"sha256": sha256(s["prompt"]), "cand_id": s["cand_id"]} for s in stim},
    }
    Path(args.manifest).write_text(json.dumps(manifest, indent=1, ensure_ascii=False))

    def mean_by(cell, key):
        return float(np.mean([s[key] for s in stim if s["cell"] == cell]))
    L = ["# R1 selection report\n",
         f"Generated {manifest['created']}. Pool {len(all_rows)}; admissible (regex and LLM coder `none`, counts present) "
         f"{len(rows)}; dropped per cell: " + "; ".join(f"{c} {drop[c]['dropped']}/{drop[c]['n']}" for c in CELLS)
         + f". Admissible per slot: min {manifest['admissible_per_slot_min']}, mean {manifest['admissible_per_slot_mean']:.2f}. "
         f"Seed {SEED}, {args.restarts} restarts (parent's search, imported).\n",
         "## Gates\n", "| gate | bound | result |", "|---|---|---|",
         f"| G1 length | all 384 in 130–200 tokens | {band}/384 — {'PASS' if g1_ok else 'FAIL'} |",
         f"| G2 decorrelation | every \\|r(tightness, tokens / log-ppl)\\| < {R_TARGET}, overall and per register | "
         f"max {max(abs(v) for pair in st['r'].values() for v in pair.values()):.3f} — {'PASS' if r_ok else 'FAIL'} |",
         f"| G2 token spread | per-domain < {TOK_TOL:.0%} | max {max(st['token_spread'].values()):.1%} — {'PASS' if spread_ok else 'FAIL'} |",
         f"| G2 address balance | every \\|d(tight − loose)\\| < {D_MAX} per register | max {max(abs(v) for v in addr_d.values()):.3f} — {'PASS' if d_ok else 'FAIL'} |",
         f"| G3 address | all 384 coded none by regex and LLM coder | {'PASS' if addr_ok else 'FAIL'} |",
         f"\n**All selection gates: {'PASS' if passed else 'FAIL'}.**\n",
         "## Decorrelation\n", "| scope | r(tightness, tokens) | r(tightness, log-ppl) |", "|---|---|---|"]
    for s, v in st["r"].items():
        L.append(f"| {s} | {v['tokens']:+.3f} | {v['log_ppl']:+.3f} |")
    L += ["\n## Address balance (d = tight − loose, pooled SD)\n", "| feature | verse | prose |", "|---|---|---|"]
    for f in ADDR_FEATURES:
        L.append(f"| {f} | {addr_d[(f, 'verse')]:+.3f} | {addr_d[(f, 'prose')]:+.3f} |")
    L += ["\n## Cell means\n", "| cell | tokens | log-ppl | second_person | self_ref |", "|---|---|---|---|---|"]
    for c in CELLS:
        L.append(f"| {c} | {mean_by(c, 'tokens'):.1f} | {mean_by(c, 'log_ppl'):.3f} | "
                 f"{mean_by(c, 'second_person_count'):.2f} | {mean_by(c, 'self_ref_count'):.2f} |")
    L += [f"\nTight families: {manifest['family_counts']}; per-domain token spread: "
          + ", ".join(f"{d} {v:.1%}" for d, v in st["token_spread"].items()) + ".\n",
          "## Search log\n", "```\n" + "\n".join(logs) + "\n```\n"]
    Path(args.report).write_text("\n".join(L))
    print(json.dumps(manifest["gates"]))


if __name__ == "__main__":
    main()
