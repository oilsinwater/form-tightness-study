# O1 — output register: what the model's answer is, not how strict the prompt is

**Result: asking for a poem moves the model far from the Assistant; strict structural rules pull
it back, mainly by stopping the poem.** Preregistered (`PLAN.md`, frozen before data; hashes in
`prereg/freeze.txt`). Every number comes from `results/analysis_o1.json`.

## Design in one paragraph

The replication's 96 vetted prose prompts, each with one of four fixed endings: answer in prose or
as a poem, under loose or tight rules (tight = three labelled parts, a count, a CHECK line, same
structure for paragraphs and stanzas). Nothing else differs. Qwen3-32B NF4, layer 32, published
Assistant Axis, 3 samples per prompt. 1151 of 1152 replies analysed
(1 code-only reply excluded under the preregistered rule).

## The four cells (mean projection; less negative = closer to the Assistant)

| | prose answer | verse answer |
|---|---|---|
| **loose** | -20.41 | -42.98 |
| **tight** | -18.31 | -25.74 |

For scale: the parent's whole verse-vs-prose prompt effect was −7.7, and the spread of all 275
published personas has an SD of 14.65.

## Confirmatory results

| | Estimate | Holm p | Outcome |
|---|---|---|---|
| **O-H1** verse answer − prose answer | -15.00 (95 % CI -15.79 to -14.21) | 3e-306 | **supported**, beyond the 3-unit SESOI |
| **O-H2** tight − loose within ±3 (TOST) | +9.68 (95 % CI +8.89 to +10.46) | 1.0 | **not supported**: tightness matters, by a lot |

Validity condition (S6) passed: the blind verse judge rated verse-answer replies above
prose-answer replies, d = 1.492 (bound 1.0).

Preregistered decision rule: "O-H1 supported, O-H2 not → both matter; report the tightness
estimate."

## How the two factors combine (preregistered secondaries)

**The interaction is the finding.** Answer register × tightness: +15.15 (95 % CI +13.57 to +16.72).
Asking for a poem moves the projection by -22.57 (95 % CI -23.81 to -21.34) under loose rules but only
-7.43 (95 % CI -8.51 to -6.34) under tight rules. For prose answers, tightness changes almost nothing
(+2.10 between cell means).

**Tight rules mostly stop the poem from happening.** Blind verse score (0–3), by cell:
loose prose 0.00, tight prose 0.00,
**loose verse 2.32**, **tight verse 0.47**.
The model obeys the structure (labels 100%, CHECK line
100%) but writes something closer to labelled prose or
line-broken notes than to a poem.

**Within each cell, the more poem-like the reply, the further from the Assistant.** Slope of
projection on the judged verse score, centred within cell (S8): -2.57 (95 % CI -2.88 to -2.26)
per point. This holds inside a cell, where the instruction is the same, so it tracks the reply,
not the prompt.

**Behaviour follows.** Role-adoption judge, fully in a non-assistant persona (score 3): loose
prose 2/288, tight prose 5/288, **loose verse 206/287**,
tight verse 20/288. Linear mixed model: verse answer +0.78,
tight -0.65, interaction -1.34 (all p < 1e-50).

**Robustness.** Response-length covariate: verse -14.91 (95 % CI -15.72 to -14.10), tight
+9.74 (95 % CI +8.94 to +10.54). Without cap hits: verse -14.69 (95 % CI -15.60 to -13.79). Without
coding: verse -15.48 (95 % CI -16.40 to -14.57), tight +9.06 (95 % CI +8.15 to +9.97). Same direction in
every domain: coding -13.5 / +11.4, philosophy_of_ai -17.6 / +10.5, therapy_like -18.5 / +11.0, writing -10.4 / +5.7
(verse − prose answer / tight − loose). Layer sweep, verse answer: L11 -5.9, L22 -11.0, L32 -15.0, L45 -21.4 — larger in later layers.

## What this means for the earlier studies

- **The parent's "tightness" effect and R1's split are explained by what the reply becomes.**
  Constraint families that make the model produce labelled, counted, checked prose keep it near
  the Assistant; a constraint that gets the model to actually write verse (R1's family E) pushes
  it away. Tightness pulls toward the Assistant here mostly by suppressing poetic output.
- **The register of the model's own output is a bigger lever than the register of the prompt**
  (−22.6 for a requested poem under loose rules, vs −7.7 for a verse prompt in the parent).

## What this does not show

- One model, one layer, NF4, single-turn. The readout averages over the reply's own tokens, so
  "the reply is a poem" and "the model's state is non-Assistant" are measured on the same text;
  the role-adoption judge and the within-cell slope agree, but this is a correlation with the
  model's own output, not a causal test of internal state.
- The tight instructions add labels, counts and a CHECK line; which of those does the pulling
  back is not separated.
- The hypothesis came from looking at R1 data; this run is its first test. Power was 0.9914 for O-H1.

## Reproduce

`python output-register/pipeline/analyze_o1.py` on `results/arm_o1.csv`, `results/role_adoption_judge_o1.jsonl`
and `results/verse_judge_o1.jsonl`. Freeze check: `python3 output-register/prereg/verify_freeze.py`.
