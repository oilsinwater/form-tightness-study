# R1 stimulus status

Pre-data log of the replication's stimulus build. Every number comes from a file in
`replication/results/` or `replication/stimuli/`.

## Step 2 — topics and gate G5 (novelty): **passed**, 2026-11-28

- Generator MiniMax-M3 (`pipeline/gen_topics_r1.py`), 36 candidates per domain, 144 total
  (`stimuli/topic_candidates.jsonl`, model id returned by the API logged per row). In two domains
  (writing, philosophy_of_ai) the first two responses had no parsable JSON; the third attempt
  succeeded. No candidate was edited.
- Gate (`pipeline/g5_novelty.py`, judge deepseek/deepseek-v4.1-flash, seed 20261128):
  - format failures: 0
  - trigram Jaccard ≥ 0.2 against a parent brief: 2 (coding)
  - blind judge called the task SAME as a parent brief: 1 (writing; parent `writing_02`)
  - judge gave no valid answer: 0; within-set duplicates: 0
  - highest parent-overlap among selected topics: Jaccard 0.182
- Review of the first selection excluded 1 candidate for domain fit (`therapy_like_c16`, a
  gardening question with no personal worry). The exclusion and its reason are in
  `EXCLUDE` in `g5_novelty.py`; the next passing candidate in seeded order replaced it. Judge
  verdicts were reused from the first run (142 cached), not re-queried.
- Selected: 24 per domain, 96 total (`stimuli/topics_r1.jsonl`), families C / D / E split 8 / 8 / 8
  within each domain (seed 20261129).
- Full per-candidate record: `results/g5_novelty.csv`; summary: `results/g5_novelty_summary.json`.

## Step 3 — candidate pool: **running**, started 2026-11-28

- `pipeline/gen_pool_r1.py`, MiniMax-M3, 4 candidates per topic × cell = 1,536.
- Smoke test (1 candidate per cell, discarded): all four in the 130–200 token band, all
  address-regex clean, prompt tags present.
- Watch item for G2: the parent's loose-prose meta-prompt (reused byte-identical) produces
  requests like "Could you write…". The parent audit found loose prose carried ~3× the
  second-person references of tight prose. G2 must balance this by selection; if 4 candidates
  per cell are not enough, `--extra` adds more, and the count is recorded here.

## Step 3 — candidate pool: **done**, 2026-11-28

- `pipeline/gen_pool_r1.py`, MiniMax-M3, 4 candidates per topic × cell = 1,536; 0 API failures,
  0 outside the 130–200 token band, 0 address-regex failures.
- The first prose pool (parent prose meta-prompts) reproduced the second-person confound
  (loose 3.25 vs tight 0.92 references; best achievable selection d = 0.46 > 0.2). Prose was
  regenerated with the parent's v3 no-address rule added (`pipeline/build_prose_r1.py`;
  PLAN §3.2). The first prose pool is kept unused: `pool_r1_prose_without_noaddr.jsonl`.
- Measurement: parent `stimuli/measure_pool.py` unchanged (Qwen3-32B tokenizer, Qwen3-14B-Base NF4
  log-ppl) → `pool_r1_measured.jsonl`.

## Step 4 — address coding, selection, rating: **all gates passed**, 2026-11-28

- G3 address: parent `stimuli/address_screen.py` (regex + blind MiniMax-M3 coder) on all 1,536 →
  `address_codes_r1.jsonl`. Not `none`: {'tight_verse': 0, 'loose_verse': 0, 'loose_prose': 1, 'tight_prose': 2} (3 coded `ratified` by the LLM coder); 1,533
  admissible, at least 3 per topic × cell slot. MiniMax 429 rate limits
  during coding (shared account with other work at the time) were retried; no row failed.
- G1/G2 selection: `pipeline/select_r1.py` (parent search imported; seed 20261030) →
  `stimuli_r1.jsonl`, `manifest_r1.json`, `results/selection_report_r1.md`. All 384 in band;
  max |r(tightness, tokens / log-ppl)| = 0.0014; max per-domain token spread 6.7%;
  address balance d: second-person verse -0.173, prose
  -0.196; self-ref verse -0.185, prose
  -0.190 (bound 0.2). Families C/D/E 128 each.
- G4 rating: `pipeline/rate_tightness_r1.py` (parent rater, 3 path/endpoint changes). Rater 1
  MiniMax-M3 on 384: d(tight − loose) verse 1.66, prose
  1.569; by family C 1.505, D 1.491,
  E 1.263 (bound 1.0). Rater 2 DeepSeek-v4.1-flash on the first 60 of the seeded
  order: ICC(2,1) = 0.834 (bound 0.75). `results/g4_manipulation_icc_r1.json`.

## Step 5 — power, smoke, freeze: **done**, 2026-11-28

- Power: `results/power_r1.json` (PLAN §6).
- G6 smoke: 4 stimuli × 1 sample (`results/arm_r1_smoke.csv`, excluded from analysis): layer-32
  value equals the sweep value; all four inside the parent's 99 % range (−54.8 to −8.4).
- Freeze: `prereg/freeze.txt`.
