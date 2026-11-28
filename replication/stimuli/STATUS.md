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
