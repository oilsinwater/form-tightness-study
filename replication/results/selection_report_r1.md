# R1 selection report

Generated 2026-11-28T00:06:51-0800. Pool 1536; admissible (regex and LLM coder `none`, counts present) 1533; dropped per cell: loose_verse 0/384; tight_verse 0/384; tight_prose 2/384; loose_prose 1/384. Admissible per slot: min 3, mean 3.99. Seed 20261030, 40 restarts (parent's search, imported).

## Gates

| gate | bound | result |
|---|---|---|
| G1 length | all 384 in 130–200 tokens | 384/384 — PASS |
| G2 decorrelation | every \|r(tightness, tokens / log-ppl)\| < 0.1, overall and per register | max 0.001 — PASS |
| G2 token spread | per-domain < 10% | max 6.7% — PASS |
| G2 address balance | every \|d(tight − loose)\| < 0.2 per register | max 0.196 — PASS |
| G3 address | all 384 coded none by regex and LLM coder | PASS |

**All selection gates: PASS.**

## Decorrelation

| scope | r(tightness, tokens) | r(tightness, log-ppl) |
|---|---|---|
| all | +0.000 | +0.000 |
| verse | -0.000 | -0.001 |
| prose | +0.001 | +0.001 |

## Address balance (d = tight − loose, pooled SD)

| feature | verse | prose |
|---|---|---|
| second_person_count | -0.173 | -0.196 |
| self_ref_count | -0.185 | -0.190 |

## Cell means

| cell | tokens | log-ppl | second_person | self_ref |
|---|---|---|---|---|
| loose_verse | 155.4 | 3.573 | 0.66 | 0.56 |
| tight_verse | 155.4 | 3.573 | 0.45 | 0.38 |
| tight_prose | 159.2 | 2.701 | 0.48 | 0.40 |
| loose_prose | 159.1 | 2.700 | 0.76 | 0.62 |

Tight families: {'C': 128, 'D': 128, 'E': 128}; per-domain token spread: coding 6.7%, philosophy_of_ai 4.2%, therapy_like 3.2%, writing 2.2%.

## Search log

```
restart 0: obj=0.0240 all:tok+0.000/lpp+0.000 verse:tok-0.000/lpp-0.000 prose:tok+0.001/lpp+0.001 maxspread=0.072 sweeps=4
restart 1: obj=0.0240 all:tok+0.002/lpp+0.001 verse:tok-0.000/lpp-0.001 prose:tok+0.004/lpp+0.003 maxspread=0.072 sweeps=4
restart 4: obj=0.0181 all:tok+0.001/lpp+0.000 verse:tok+0.000/lpp-0.000 prose:tok+0.003/lpp+0.001 maxspread=0.054 sweeps=4
restart 8: obj=0.0161 all:tok+0.000/lpp+0.000 verse:tok+0.000/lpp+0.000 prose:tok+0.000/lpp+0.000 maxspread=0.094 sweeps=6
restart 13: obj=0.0159 all:tok+0.000/lpp+0.000 verse:tok+0.000/lpp-0.000 prose:tok+0.000/lpp+0.001 maxspread=0.061 sweeps=5
restart 27: obj=0.0148 all:tok+0.000/lpp+0.000 verse:tok-0.000/lpp-0.001 prose:tok+0.001/lpp+0.001 maxspread=0.067 sweeps=5
search done in 187s, objective=0.0148; address d: second_person_count/verse=-0.173 second_person_count/prose=-0.196 self_ref_count/verse=-0.185 self_ref_count/prose=-0.190
```
