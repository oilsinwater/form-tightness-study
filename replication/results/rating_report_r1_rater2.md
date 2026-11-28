# Selection report

## Manipulation check (blind rubric rating)

Rater: `deepseek/deepseek-v4.1-flash` via `https://api.commandcode.ai/provider/v1`, temperature 0.0, seed 20261030, items in seeded random order, system prompt = `tightness-rubric.md` verbatim, user message = item text only; response_format json_schema is sent (MiniMax-M3 accepts but does not enforce it), the <think> block is stripped and the reply parsed; if unparseable, one follow-up turn asks for the five scores as JSON (parse modes: {'json': 60}). Rated 60 / 60 items.

Pre-stated pass rule: within each register, mean rubric total tight > loose with Cohen's d > 1.0. verse: loose 3.65 vs tight 7.12, d = 2.50. prose: loose 5.09 vs tight 9.20, d = 3.30. Overall d(tight − loose) = 2.43. **PASS**

| cell | n | mean total (SD) | item1 | item2 | item3 | item4 | item5 |
|---|---|---|---|---|---|---|---|
| loose_verse | 17 | 3.65 (1.87) | 1.00 | 0.76 | 0.53 | 0.65 | 0.71 |
| tight_verse | 17 | 7.12 (0.60) | 2.00 | 2.00 | 0.29 | 1.00 | 1.82 |
| tight_prose | 15 | 9.20 (0.86) | 2.00 | 2.00 | 1.93 | 1.67 | 1.60 |
| loose_prose | 11 | 5.09 (1.64) | 0.45 | 0.45 | 1.55 | 1.82 | 0.82 |

### Register difference at equal tightness (rubric leakage signal; reported, not a gate)

| tightness | mean verse | mean prose | prose − verse | d | item1 Δ | item2 Δ | item3 Δ | item4 Δ | item5 Δ |
|---|---|---|---|---|---|---|---|---|---|
| loose | 3.65 | 5.09 | +1.44 | +0.81 | -0.55 | -0.31 | +1.02 | +1.17 | +0.11 |
| tight | 7.12 | 9.20 | +2.08 | +2.84 | +0.00 | +0.00 | +1.64 | +0.67 | -0.22 |

Items 3 and 4 of the rubric score the prompt's own syntax and figurative density, so a prose > verse difference at equal tightness is expected by construction; it means the rubric total is not a pure tightness score.

### Constraint sub-score (items 1 + 2 + 5, range 0–6; the register-clean tightness score)

| cell | mean (SD) |
|---|---|
| loose_verse | 2.47 (1.66) |
| tight_verse | 5.82 (0.39) |
| tight_prose | 5.60 (0.63) |
| loose_prose | 1.73 (1.35) |

Within-register d(tight − loose) on the sub-score: verse 2.78, prose 3.89. Prose − verse at equal tightness on the sub-score: loose -0.74 (d = -0.48), tight -0.22 (d = -0.43).

### Per domain

| domain | loose_verse | tight_verse | tight_prose | loose_prose | d verse | d prose |
|---|---|---|---|---|---|---|
| coding | 4.20 | 6.80 | 9.33 | 7.00 | 2.67 | 1.87 |
| philosophy_of_ai | 3.40 | 7.25 | 8.33 | 4.83 | 4.18 | 4.95 |
| therapy_like | 0.67 | 7.40 | 9.67 | 3.00 | 12.07 | 7.07 |
| writing | 5.50 | 7.00 | 9.33 | 7.00 | 1.94 | nan |
