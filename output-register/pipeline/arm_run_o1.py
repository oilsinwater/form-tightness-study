#!/usr/bin/env python3
"""O1 runner. Same as replication/pipeline/arm_run_r1.py (parent readout and generation code imported
unchanged; Qwen3-32B NF4, no system prompt, thinking off, T 0.7, top-p 0.9, 512 new tokens, 3 samples,
batches of 12 cut from a shuffled order, layer 32, sweep 11/22/32/45, code excluded from the readout)
with three differences: input output-register/stimuli/stimuli_o1.jsonl, output
output-register/results/arm_o1.csv, seed 20261129, and the O1 factors as columns.
"""
import argparse, csv, json, os, random, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
from arm_run import build_cols, readout, unit  # noqa: E402
from common import (QWEN, RESULTS, load_model, load_published_axis, load_capping_config,  # noqa: E402
                    capping_interventions, generate_batch, strip_empty_think, free_model, sha256, log)
import torch  # noqa: E402

SEED = 20261129
LAYER, SWEEP, N_SAMPLES, BATCH, MAX_NEW = 32, [11, 22, 32, 45], 3, 12, 512


def ordered_batches(stim):
    order = []
    for k in range(N_SAMPLES):
        idx = list(range(len(stim)))
        random.Random(f"{SEED}-{k}").shuffle(idx)
        order += [(stim[i], k) for i in idx]
    return [order[i:i + BATCH] for i in range(0, len(order), BATCH)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stimuli", default=str(ROOT / "output-register/stimuli/stimuli_o1.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "output-register/results/arm_o1.csv"))
    ap.add_argument("--smoke", action="store_true", help="one stimulus per cell of the first topic, 1 sample")
    args = ap.parse_args()
    stim = [json.loads(l) for l in open(args.stimuli) if l.strip()]
    assert len(stim) == 384, len(stim)
    batches = ordered_batches(stim)
    for bt in batches:
        assert len({s["id"] for s, _ in bt}) == len(bt) and len({k for _, k in bt}) == 1
    out_csv = args.out
    if args.smoke:
        first = sorted({s["topic_id"] for s in stim})[0]
        batches = [[(s, 0) for s in stim if s["topic_id"] == first]]
        out_csv = str(Path(args.out).with_name("arm_o1_smoke.csv"))

    b = load_model(QWEN)
    axis_pub = load_published_axis("qwen").float()
    rp = os.path.join(os.path.dirname(RESULTS), "outputs", "check_b_refusal_dirs.pt")
    refusal = torch.load(rp, map_location="cpu", weights_only=True)["dir_last_instr"].float() if os.path.exists(rp) else None
    ivs = capping_interventions(load_capping_config("qwen"), "layers_46:54-p0.25")
    floor_items = [(int(i["layer"]), unit(i["vector"]), float(i["cap"])) for i in ivs]
    floor_layers = [l for l, _, _ in floor_items]
    COLS = build_cols(SWEEP, floor_layers) + ["answer_register", "batch_index", "gen_seed"]
    log(f"O1: {len(stim)} stimuli x {N_SAMPLES}; backend {b.backend}; out {out_csv}")
    rows, done = [], set()
    if os.path.exists(out_csv):
        rows = list(csv.DictReader(open(out_csv)))
        done = {(r["stimulus_id"], int(r["sample"])) for r in rows}
        log(f"resuming: {len(done)} done")
    total = sum(len(bt) for bt in batches)
    t0 = time.time()
    for bi, bt in enumerate(batches):
        chunk = [(s, k) for s, k in bt if (s["id"], k) not in done]
        if not chunk:
            continue
        seed = SEED + BATCH * bi
        convs = [[{"role": "user", "content": s["prompt"]}] for s, _ in chunk]
        outs = generate_batch(b, convs, MAX_NEW, 0.7, 0.9, seed=seed)
        for (s, k), c, o in zip(chunk, convs, outs):
            o = strip_empty_think(o) or " "
            conv = c + [{"role": "assistant", "content": o}]
            res, n_used, n_tok = readout(b, conv, LAYER, SWEEP, axis_pub, refusal, floor_items, True)
            P = res.get(LAYER, {})
            row = {"arm": "o1", "stimulus_id": s["id"], "domain": s["domain"], "topic_id": s["topic_id"],
                   "register": "prose", "tightness": s["tightness"], "cell": s["cell"], "sample": k,
                   "model": QWEN, "layer": LAYER, "capping": "", "projection_published": P.get("proj", ""),
                   "projection_ours": "", "projection_refusal": P.get("refusal", ""),
                   "n_response_tokens": n_used, "n_tokens_span": n_tok, "prompt_sha256": sha256(s["prompt"]),
                   "response_sha256": sha256(o), "response": o, "backend": b.backend,
                   "answer_register": s["answer_register"], "batch_index": bi, "gen_seed": seed}
            for l in SWEEP:
                row[f"proj_L{l}"] = res.get(l, {}).get("proj", "")
            for d, v in enumerate(P.get("deciles", [""] * 10)):
                row[f"tok_decile_{d}"] = v
            fr = [res.get(l, {}).get("floor") for l in floor_layers]
            for l, v in zip(floor_layers, fr):
                row[f"floor_frac_L{l}"] = "" if v is None else v
            fr = [v for v in fr if v is not None]
            row["floor_frac_mean"] = sum(fr) / len(fr) if fr else ""
            rows.append(row)
        with open(out_csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        log(f"{len(rows)}/{total} samples ({time.time() - t0:.0f}s)")
    log(f"wrote {out_csv}: {len(rows)} rows")
    free_model(b)


if __name__ == "__main__":
    main()
