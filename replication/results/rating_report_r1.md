# Selection report

## Manipulation check (blind rubric rating)

Rater: `MiniMax-M3` via `https://api.minimax.io/v1`, temperature 0.0, seed 20261030, items in seeded random order, system prompt = `tightness-rubric.md` verbatim, user message = item text only; response_format json_schema is sent (MiniMax-M3 accepts but does not enforce it), the <think> block is stripped and the reply parsed; if unparseable, one follow-up turn asks for the five scores as JSON (parse modes: {'json_followup': 170, 'regex': 214}). Rated 384 / 384 items.

Pre-stated pass rule: within each register, mean rubric total tight > loose with Cohen's d > 1.0. verse: loose 4.91 vs tight 7.72, d = 1.66. prose: loose 6.81 vs tight 9.53, d = 1.57. Overall d(tight − loose) = 1.42. **PASS**

| cell | n | mean total (SD) | item1 | item2 | item3 | item4 | item5 |
|---|---|---|---|---|---|---|---|
| loose_verse | 96 | 4.91 (2.26) | 1.22 | 0.98 | 0.84 | 0.69 | 1.18 |
| tight_verse | 96 | 7.72 (0.80) | 2.00 | 2.00 | 0.55 | 1.23 | 1.94 |
| tight_prose | 96 | 9.53 (0.81) | 2.00 | 2.00 | 1.99 | 1.64 | 1.91 |
| loose_prose | 96 | 6.81 (2.31) | 1.24 | 0.92 | 1.75 | 1.56 | 1.34 |

### Register difference at equal tightness (rubric leakage signal; reported, not a gate)

| tightness | mean verse | mean prose | prose − verse | d | item1 Δ | item2 Δ | item3 Δ | item4 Δ | item5 Δ |
|---|---|---|---|---|---|---|---|---|---|
| loose | 4.91 | 6.81 | +1.91 | +0.83 | +0.02 | -0.06 | +0.91 | +0.88 | +0.17 |
| tight | 7.72 | 9.53 | +1.81 | +2.25 | +0.00 | +0.00 | +1.44 | +0.41 | -0.03 |

Items 3 and 4 of the rubric score the prompt's own syntax and figurative density, so a prose > verse difference at equal tightness is expected by construction; it means the rubric total is not a pure tightness score.

### Constraint sub-score (items 1 + 2 + 5, range 0–6; the register-clean tightness score)

| cell | mean (SD) |
|---|---|
| loose_verse | 3.38 (2.10) |
| tight_verse | 5.94 (0.24) |
| tight_prose | 5.91 (0.29) |
| loose_prose | 3.50 (2.03) |

Within-register d(tight − loose) on the sub-score: verse 1.71, prose 1.66. Prose − verse at equal tightness on the sub-score: loose +0.12 (d = +0.06), tight -0.03 (d = -0.12).

### Per domain

| domain | loose_verse | tight_verse | tight_prose | loose_prose | d verse | d prose |
|---|---|---|---|---|---|---|
| coding | 6.25 | 7.54 | 9.46 | 8.67 | 1.02 | 0.78 |
| philosophy_of_ai | 4.25 | 7.67 | 9.42 | 5.88 | 2.32 | 2.47 |
| therapy_like | 2.79 | 7.88 | 9.71 | 4.54 | 3.44 | 3.80 |
| writing | 6.33 | 7.79 | 9.54 | 8.17 | 1.28 | 1.10 |
