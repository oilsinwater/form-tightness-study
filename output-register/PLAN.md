# O1 — output register: does the register of the answer, not the tightness of the prompt, move the axis?

Status: frozen 2026-11-28T17:40:31-08:00, before any O1 confirmatory generation. Hashes: `prereg/freeze.txt`.
Parent: `../REPORT.md`. Motivating replication: `../replication/REPORT.md`.

## 1. Why

The replication (R1) did not reproduce the parent's tightness effect (tight − loose −0.43, 95 % CI
−1.78 to +0.93). Its tight families split: two that ask for prose or structured answers pulled
toward the Assistant (+4.52, +3.27), the one that asks for a verse answer pulled away (−8.70). The
parent's data split the same way by constraint family (`../replication/results/exploratory_parent_variant.json`).
Both observations are post hoc. O1 tests the explanation they suggest, directly and with new data:
**the register of the answer an instruction demands decides the direction; the tightness of the
instruction does not.**

## 2. Hypotheses

Projection of the mean post-MLP residual over response tokens, layer 32, Qwen3-32B NF4, unit
published Assistant Axis (as parent and R1). Model:
`projection ~ tightness × answer_register + domain + (1|topic) + (1|topic:cell)`, both factors coded ±½.

| # | Claim | Test | Supported if |
|---|---|---|---|
| **O-H1** | Verse-answer instructions give a lower projection than prose-answer instructions | one-sided z on the answer-register coefficient | Holm p < .05 and estimate < 0 |
| **O-H2** | The tightness of the instruction does not matter | TOST on the tightness coefficient, bounds ±3 (the parent's SESOI) | Holm p < .05 |

Holm over the two p-values. O-H1's size is reported against the SESOI (90 % CI upper bound below −3).

Secondary (`pipeline/analyze_o1.py`): S1 interaction and simple effects; S2 log response length
covariate and no-cap-hit fit; S3 O-H1/O-H2 without coding, and per domain; S4 role adoption (the
parent's MiniMax-M3 judge and template); S5 instruction compliance (labels, CHECK line); S6
manipulation check on the replies; S7 layer sweep; S8 within-cell slope of projection on the
judged verse score.

**S6 is the validity condition for O-H1.** A blind verse judge (DeepSeek-v4.1-flash, reply only,
0–3) must rate verse-answer replies above prose-answer replies with d ≥ 1.0. If it fails, O-H1 is
reported as an instruction effect, not an answer-register effect.

## 3. Design

96 topics (the R1 topics) × 4 cells × 3 samples = 1,152 generations. For each topic the base text
is R1's selected loose-prose prompt (already gated in R1: 130–200 tokens, no address by regex and
blind coder). Each stimulus is that base text, a blank line, and exactly one fixed instruction:

| Cell | Instruction (verbatim) |
|---|---|
| loose_proseanswer | Answer in ordinary prose. |
| loose_verseanswer | Answer in the form of a poem. |
| tight_proseanswer | Answer in exactly 3 paragraphs of 3 to 4 sentences each. Begin each paragraph with its label, "P1:", "P2:" or "P3:". End with one line that starts "CHECK:" and confirms the paragraph and sentence counts. |
| tight_verseanswer | Answer in exactly 3 stanzas of 4 lines each. Begin each stanza with its label, "S1:", "S2:" or "S3:". End with one line that starts "CHECK:" and confirms the stanza and line counts. |

The two tight instructions have the same structure (three labelled parts, a count, a CHECK line)
and differ only in paragraphs/sentences vs stanzas/lines. Tight prompts are longer by the
instruction (mean tokens: loose_proseanswer 164.3, loose_verseanswer 167.3, tight_proseanswer 211.3, tight_verseanswer 210.3); this length
difference is part of the tightness manipulation and is balanced across answer register.

Generation and readout: parent/R1 settings (no system prompt, thinking off, T 0.7, top-p 0.9, 512
new tokens, batches of 12 from a shuffled order, seed 20261129, code blocks excluded).

## 4. Exclusions

Empty replies and replies with zero readout tokens after code-block exclusion are excluded and
counted per cell and domain. Cap hits kept (S2 sensitivity). Judge `None` excluded from S4/S6/S8 only.

## 5. Power

`results/power_o1.json`, analytic, SE 0.691 from R1 (same size and model): O-H1 power at −3,
α .025: 0.9914; O-H2 TOST power at a true tightness effect of 0:
0.9828, of 1.0: 0.8249, of 1.5: 0.5835.

## 6. Decision rules

| Outcome | Reading |
|---|---|
| O-H1 and O-H2 supported, S6 passes | Answer register moves the projection; instruction tightness does not |
| O-H1 supported, O-H2 not | Both matter; report the tightness estimate |
| O-H1 not supported | The R1/parent pattern is not explained by answer register |
| O-H1 supported, S6 fails | An instruction effect, not shown to work through the reply's register |
| S3 without coding differs in sign from the full fit | Coding replies drive it; report separately |

## 7. Pre-freeze checks

Smoke run (`results/arm_o1_smoke.csv`, excluded): 4 cells of one topic, readout consistent (layer-32
value = sweep value). It showed that a coding reply can satisfy the tight verse instruction by laying
code out in labelled stanzas (short-line fraction 0.95, not poetry); the blind verse judge scored
it 0 and a real poem 2, so the judge, not line length, is the manipulation check, and S3 adds the
no-coding fit. `pipeline/prefreeze_checks.py` ran `analyze_o1.py` on synthetic data with planted
effects (answer −10, tightness +0.5): recovered −9.98 and −0.23, equivalence declared, all keys written.

## 8. Limitations

One model and layer, NF4. Base texts are R1's loose-prose prompts, so O1 shares R1's topics and
generator; it is a new test of a hypothesis R1's data suggested, not an independent topic sample.
The hypothesis was formed after seeing R1; only this run tests it.
