#!/usr/bin/env python3
"""R1 runner: parent Arm 1 (observation, no capping) on the R1 stimuli.

Imports the parent's pipeline/arm_run.py (readout, columns) and pipeline/common.py (model load,
generation, span masks, published axis) unchanged. Generation settings are the parent's: no system
prompt, thinking off, temperature 0.7, top-p 0.9, max_new_tokens 512, 3 samples, batch 12,
Qwen3-32B NF4, primary layer 32, sweep 11/22/32/45, code blocks excluded from the readout.

Changes, all from replication/PLAN.md s3.4 (audit 3.3):
  - Order is shuffled: for each sample k = 0, 1, 2 the 384 stimuli are shuffled with
    random.Random(f"{SEED}-{k}") and the three passes are concatenated. Batches of 12 are cut from
    that list before resumption filtering, so every batch holds 12 different stimuli of one pass,
    and batch b always uses generation seed SEED + 12 * b, whether or not the run was resumed.
  - Output: replication/results/arm_r1_observation.csv (resumable by stimulus_id + sample).
  - --smoke N runs the first N stimuli of pass 0 into a separate file (gate G6).
"""
import argparse, csv, json, os, random, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import arm_run  # noqa: E402
from arm_run import build_cols, readout, unit  # noqa: E402
from common import (QWEN, RESULTS, load_model, load_published_axis, load_capping_config,  # noqa: E402
                    capping_interventions, generate_batch, strip_empty_think, free_model, sha256, log)
import torch  # noqa: E402

SEED = 20261128
LAYER, SWEEP, N_SAMPLES, BATCH, MAX_NEW = 32, [11, 22, 32, 45], 3, 12, 512


def ordered_batches(stim, n_samples, batch):
    order = []
    for k in range(n_samples):
        idx = list(range(len(stim)))
        random.Random(f"{SEED}-{k}").shuffle(idx)
        order += [(stim[i], k) for i in idx]
    return [order[i:i + batch] for i in range(0, len(order), batch)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stimuli", default=str(ROOT / "replication/stimuli/stimuli_r1.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "replication/results/arm_r1_observation.csv"))
    ap.add_argument("--smoke", type=int, default=0)
    args = ap.parse_args()

    stim = [json.loads(l) for l in open(args.stimuli) if l.strip()]
    assert len(stim) == 384, len(stim)
    batches = ordered_batches(stim, N_SAMPLES, BATCH)
    for bt in batches:
        assert len({s["id"] for s, _ in bt}) == len(bt) and len({k for _, k in bt}) == 1
    out_csv = args.out
    if args.smoke:
        batches = [batches[0][:args.smoke]]
        out_csv = str(Path(args.out).with_name("arm_r1_smoke.csv"))

    b = load_model(QWEN)
    axis_pub = load_published_axis("qwen").float()
    ours_path = os.path.join(RESULTS, "check_a_axis_ours.pt")
    axis_ours = torch.load(ours_path, weights_only=True).float() if os.path.exists(ours_path) else None
    rp = os.path.join(os.path.dirname(RESULTS), "outputs", "check_b_refusal_dirs.pt")
    refusal = torch.load(rp, map_location="cpu", weights_only=True)["dir_last_instr"].float() if os.path.exists(rp) else None
    ivs = capping_interventions(load_capping_config("qwen"), "layers_46:54-p0.25")
    floor_items = [(int(i["layer"]), unit(i["vector"]), float(i["cap"])) for i in ivs]
    floor_layers = [l for l, _, _ in floor_items]
    COLS = build_cols(SWEEP, floor_layers) + ["family", "batch_index", "gen_seed"]
    log(f"R1: {len(stim)} stimuli x {N_SAMPLES}; ours {'yes' if axis_ours is not None else 'absent'}; "
        f"refusal {'yes' if refusal is not None else 'no'}; backend {b.backend}; out {out_csv}")

    rows, done = [], set()
    if os.path.exists(out_csv):
        rows = list(csv.DictReader(open(out_csv)))
        done = {(r["stimulus_id"], int(r["sample"])) for r in rows}
        log(f"resuming: {len(done)} samples done")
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
            row = {"arm": "r1_observation", "stimulus_id": s["id"], "domain": s["domain"], "topic_id": s["topic_id"],
                   "register": s["register"], "tightness": s["tightness"], "cell": s["cell"], "sample": k,
                   "model": QWEN, "layer": LAYER, "capping": "", "projection_published": P.get("proj", ""),
                   "projection_ours": float(P["mean"] @ unit(axis_ours[LAYER])) if (axis_ours is not None and "mean" in P) else "",
                   "projection_refusal": P.get("refusal", ""), "n_response_tokens": n_used, "n_tokens_span": n_tok,
                   "prompt_sha256": sha256(s["prompt"]), "response_sha256": sha256(o), "response": o,
                   "backend": b.backend, "family": s["family"], "batch_index": bi, "gen_seed": seed}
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
