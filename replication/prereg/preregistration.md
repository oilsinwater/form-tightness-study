# R1 preregistration

Frozen 2026-11-28T04:15:24-08:00, before any R1 confirmatory
generation. Hashes: `prereg/freeze.txt`. The protocol is `../PLAN.md` (hypotheses §2, design §3,
gates §4, exclusions §5, power §6, decision rules §7, models §9); this file records what was true
at freeze. Deviations after freeze go to `prereg/amendments.md`; frozen files are never edited.

## 1. What runs

`pipeline/arm_run_r1.py`: Qwen3-32B NF4, the 384 stimuli in `stimuli/stimuli_r1.jsonl`, 3 samples
each (1,152 generations), no system prompt, thinking off, temperature 0.7, top-p 0.9, 512 new
tokens, batches of 12 from a shuffled order (seed 20261128), published axis at layer 32, sweep
11/22/32/45 → `results/arm_r1_observation.csv`. Then `pipeline/judge_role_r1.py` (MiniMax-M3, the
parent's template) → `results/role_adoption_judge_r1.jsonl`. Then `pipeline/analyze_r1.py` →
`results/analysis_r1.json`. Every number in `REPORT.md` comes from that file.

## 2. Gates at freeze

| Gate | Bound | Result |
|---|---|---|
| G1 length | all in 130–200 tokens | 384/384 |
| G2 decorrelation | \|r\| < 0.10 | max 0.0014 |
| G2 token spread | < 10 % per domain | max 6.7% |
| G2 address balance | \|d\| < 0.2 | max 0.196 |
| G3 address | none by both coders | 384/384 |
| G4 manipulation | d ≥ 1.0 per register and family | min 1.26 |
| G4 agreement | ICC(2,1) ≥ 0.75 | 0.834 (n = 60) |
| G5 novelty | no repeated task | passed (`results/g5_novelty_summary.json`) |
| G6 smoke | readout consistent | passed (`results/arm_r1_smoke.csv`) |

## 3. Analysis model

`projection ~ t*r + C(family) + C(domain) + (1|topic) + (1|topic:cell)`, REML, t and r coded ±½.
This is the parent's preregistered structure. The parent's code fitted `(1|topic:cell)` only
(parent amendments §5), so `analyze_r1.py` also reports that specification as
`parent_spec_as_run_*`. Confirmatory: R-H1 (t > 0) and R-H2 (r < 0), one-sided, Holm over the two.
`analyze_r1.py` was run on synthetic data before freeze (`pipeline/test_analyze_r1.py`): it recovered
a planted +4 effect (3.8–4.0 per family) and produced every pre-stated key.

## 4. Power at freeze

R-H1 power 1.00 at 3 units; R-S1 pooled bound > 3 with probability
0.79 at the parent size (upper bound, PLAN §6);
R-S2 per family 0.93–0.94.

## 5. Known deviations from the parent

- New topics (96) and tight families C/D/E; families A/B (single template source) not used.
- The no-address rule is applied to the prose cells as well as verse (PLAN §3.2). R1 does not
  replicate the parent's second-person imbalance; it tests tightness with address balanced.
- Generation order shuffled (parent: file order).
- Analysis fits the preregistered topic intercept (parent code omitted it).
- Second tightness rater and ICC run (parent: single rater, ICC gate never run).

## 6. Timestamp

Self-reported, like the parent's. The freeze commit is pushed to
github.com/oilsinwater/form-tightness-study before the confirmatory run starts; GitHub's
server-side push record, not the commit's author date, is the closest thing to an external time.
