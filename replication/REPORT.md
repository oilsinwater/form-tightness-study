# Replication R1: does the tightness effect hold on new topics and new tight forms?

**Result: no, not as a general effect of tightness. Register replicates.** Preregistered
(`prereg/preregistration.md`, hashes in `prereg/freeze.txt`, frozen before any generation). Every
number below comes from `results/analysis_r1.json` (preregistered analysis) or
`results/exploratory_r1.json` (labelled exploratory). Parent study: `../REPORT.md`.

## What was tested

Same model, axis, layer, readout, generation settings and 2 × 2 design as the parent's Arm 1
(Qwen3-32B NF4, published Assistant Axis, layer 32, 384 prompts × 3 samples). Changed on purpose:
96 new topics; the parent's two template-derived tight forms replaced by three balanced tight
families: **C** the parent's own domain-adapted constraints (verbatim), **D** schema-bound
fields, **E** classical fixed verse forms (sonnet, villanelle, haiku); the no-address rule applied
to all four cells, so second-person reference is balanced (|d| ≤ 0.196); shuffled generation
order; the preregistered topic random intercept fitted (the parent's code omitted it; parent
amendments §5).

All pre-freeze gates passed: decorrelation |r| ≤ 0.0014; manipulation check d = 1.66
(verse) and 1.569 (prose), ≥ 1.26 in every family; two-rater
ICC(2,1) = 0.834. Power at the 3-unit SESOI was 1.00.

1132 of 1152 generations analysed. 20 excluded under the
preregistered rule (code-only replies leave zero readout tokens; all in coding, 17 tight verse and
3 tight prose). 366 hit the 512-token cap and are kept (sensitivity below).

## Confirmatory results

| | Estimate (units on the unit axis) | One-sided p (Holm) | Supported |
|---|---|---|---|
| **R-H1** tight − loose | -0.43 (95 % CI -1.78 to +0.93) | 0.732 | **no** |
| **R-H2** verse − prose | -6.72 (95 % CI -8.07 to -5.37) | 2e-22 | **yes** |

Parent Arm 1 under the same model: tight − loose +3.88 (SE 0.564), verse − prose
-7.73 (SE 0.564).

Cell means: loose prose -19.52, tight prose -23.58,
loose verse -29.86, tight verse -26.82.

Under the preregistered decision rule (`PLAN.md` §7), **the parent's tightness effect did not
replicate**. The parent result stands as one run, reported with this failure beside it. The
register effect replicates at a similar size (-0.46 role-SDs here, −0.53 in the parent).

## Secondary results (preregistered)

**R-S2 — the tight families disagree, and that is where the null comes from.** "Generalises"
required every family to show tight > loose; it did not (not generalised).
Heterogeneity across families: Wald χ²(2) = 101.0, p = 1e-22.

| Family | tight − loose | one-sided p |
|---|---|---|
| C domain-adapted (parent's own) | +4.52 (95 % CI +2.90 to +6.14) | 2e-08 |
| D schema-bound | +3.27 (95 % CI +1.48 to +5.07) | 0.0002 |
| E classical fixed form | -8.70 (95 % CI -11.21 to -6.19) | 1.0 |

**R-S1 — pooled size.** Pooled with the parent: +2.16 (SE 0.437), lower one-sided
95 % bound +1.44, not above 3. The two studies' estimates differ
(Q-test p = 1e-06), so a fixed-effect pooled number should not be read as one effect.

**R-S3 — register × tightness.** Interaction +7.24 (95 % CI +4.53 to +9.94). Simple effects:
verse +3.27 (95 % CI +0.89 to +5.66), prose -4.07 (95 % CI -5.90 to -2.23) (parent: verse +6.17, prose +1.46, as-run means).

**R-S4 — response length.** Tight prompts drew much shorter answers
(200 vs 335 tokens in prose).
With log response length as a covariate: -0.71 (95 % CI -2.10 to +0.69); without cap hits:
-0.85 (95 % CI -2.71 to +1.00). Neither changes the reading.

**R-S5 — behaviour.** Role adoption (0–3, MiniMax-M3 judge, 1152 judged, 0 failed):
tightness +0.044 (p = 0.207), register +0.040 (p = 0.252),
interaction -0.163 (p = 0.0198). The parent's behavioural register effect (+0.09) did
**not** replicate. Full adoption (score 3) is rare in every cell (3–21 of ~285). Spearman ρ between
projection and score: -0.233.

**R-S6 — domains (descriptive).** tight − loose: coding -7.37, philosophy_of_ai +5.47, therapy_like +2.46, writing -2.88.

**R-S7 — address covariates.** -0.68 (95 % CI -2.04 to +0.69); shift > 1 unit: False.

**Also reported.** Layer sweep (tight − loose): L11 +0.80, L22 -0.81, L32 -0.43, L45 -1.82.
Stimulus length and log-ppl covariates: -0.44 (95 % CI -1.79 to +0.91). The parent's as-run model
specification gives -0.44 (95 % CI -1.97 to +1.08).

## Exploratory: why family E reverses (not preregistered)

| Family / register | tight − loose | tight answer tokens | loose answer tokens |
|---|---|---|---|
| C/prose | +0.96 | 177 | 341 |
| C/verse | +7.54 | 170 | 340 |
| D/prose | +0.13 | 166 | 341 |
| D/verse | +6.35 | 156 | 318 |
| E/prose | -13.17 | 256 | 324 |
| E/verse | -4.24 | 261 | 333 |

Families C and D reproduce the parent's pattern closely: a large gap in verse (+6 to +7.5) and
almost none in prose (+0.1 to +1.0). Family E reverses in both registers, most strongly in prose
and in coding (-17.1).

The likely reason is a design flaw in E, not a property of tightness. E's constraint is that part
of the **answer** be written in a named verse form, so E changes the register of the model's
reply, not only the form of the prompt. The answers show it: tight-E replies average
24.7 short lines against 11.9 for tight C and D, and
103 name the haiku form. Verse register lowers the
projection by about 7 units in both studies, which is the size of E's reversal.

The parent's data point the same way (`results/exploratory_parent_variant.json`, recovered from
the pool by `cand_id`). The parent's two template families, A and B, also ask for a verse
answer. Selection kept mostly the non-verse family C (84 of 96 tight prose prompts, 51 of 96
tight verse), and C carried the parent's effect:

| Parent family / register | tight − loose | n generations |
|---|---|---|
| A/prose | -2.49 | 12 |
| A/verse | +1.96 | 24 |
| B/prose | -4.74 | 21 |
| B/verse | +1.62 | 106 |
| C/prose | +2.32 | 249 |
| C/verse | +10.45 | 151 |

So in both studies the constraint families that ask for prose or structured output pull toward
the Assistant (mostly in verse prompts), and the families that ask for a verse answer do not. The
A and B prose cells are small (4 and 7 prompts). The parent never recorded the variant as a factor,
and the comparison is post hoc, so treat this as a hypothesis for a new preregistered test:
**output register, not prompt tightness, decides the direction.**

## What this shows and does not show

- **Register is the robust effect.** Verse prompts sit ~7 units further from the Assistant than
  prose prompts with the same content, in two independent stimulus sets.
- **"Tight form moves the model toward the Assistant" does not hold as a general claim.** It held
  for the two constraint families that ask for prose or structured output (C, D), mainly in verse
  prompts, and reversed for the family that asks for a verse answer (E). The parent's effect was
  carried by the same kind of family (exploratory). Best current reading: the register of the
  **answer** a constraint demands matters more than how tight the prompt is.
- The behavioural trace of register seen in the parent did not replicate.
- One model, one layer, NF4 quantisation, single-turn prompts, one generator family (MiniMax-M3)
  for all stimuli. The exploratory reading of E is post hoc.

## Reproduce

`pipeline/analyze_r1.py` on `results/arm_r1_observation.csv` and `results/role_adoption_judge_r1.jsonl`
rewrites `results/analysis_r1.json`; `pipeline/exploratory_r1.py` rewrites `results/exploratory_r1.json`.
Stimulus build and gates: `stimuli/STATUS.md`. Freeze check: `python3 prereg/verify_freeze.py`.
