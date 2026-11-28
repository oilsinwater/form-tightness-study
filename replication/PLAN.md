# Replication R1 — new topics, tight forms not from the original templates

Status: **draft, pre-data, not frozen.** Written 2026-11-28. No replication stimulus, generation or
analysis exists yet. Recorded as amendment §4 in `../prereg/amendments.md`. Revised the same day to fix the gaps the
2026-11-04 audit found in the parent run (amendments §3; listed in §9 below).

This is a separate study. It does not edit, re-analyse or replace Arms 1–3 of the parent
study (`../REPORT.md`); those stand as reported. Its own commitments will be hashed in
`replication/prereg/freeze.txt` before any replication generation runs.

## 1. Why replicate

Stated before any replication data, from the parent's results files:

1. **Size not settled.** Arm 1 tight − loose = +3.87 units, SE 0.63, 95 % CI [2.64, 5.10]
   (`../results/analysis_arms12.json`). Direction is clear; "larger than the 3-unit SESOI" is not.
2. **One template source.** Tight stimuli used three constraint families rotated across
   candidates: A strict triadic, B pressure-cooker, C domain-adapted
   (`../stimuli/meta_prompts/tight_*.txt`). A and B come from the same template source, so
   "tight form" is not shown to generalise beyond it. The family of each selected stimulus was
   not balanced or recorded as a design factor.
3. **Same 96 topics.** Every estimate is conditional on one topic set.

Three facts in the parent results shape this design, and are stated here so they cannot be
chosen after the fact:

- The tightness effect was mostly in verse: simple effects verse +6.17, prose +1.46.
- Tight prompts drew much shorter responses (response tokens by cell in `analysis_arms12.json`: tight prose 169, loose
  prose 391), and 448 of 1,139 Arm 1 responses hit the 512-token cap (amendments 3.1). A response-length
  covariate gave +3.36 (SE 0.67).
- Per-domain tight − loose ranged from −1.43 (coding) to +8.69 (philosophy of AI).
- In prose, loose prompts refer to the model as "you" about 3× as often as tight prompts
  (`self_ref_count`, d = 0.74; `../results/audit_checks.json`). The audit flags that this may
  inflate the verse/prose interaction. G2 below balances it.

## 2. Hypotheses

Units, axis, layer and model as the parent: projection of the response-token mean of the
post-MLP residual at layer 32 of Qwen3-32B (NF4) on the unit-normalised published axis.

Confirmatory (Holm across R-H1 and R-H2, α = .05):

| # | Claim | Test | Supported if |
|---|---|---|---|
| **R-H1** | Tight prompts give a higher projection (closer to the Assistant) than loose prompts of the same content and register, averaged over register and tight family | `projection ~ tightness × register + family + domain + (1 \| topic) + (1 \| topic:cell)`, tight − loose (the parent's preregistered structure; parent amendments §5) | one-sided p < .05 (Holm), estimate > 0 |
| **R-H2** | Verse prompts give a lower projection than prose prompts | same model, verse − prose | one-sided p < .05 (Holm), estimate < 0 |

Secondary (reported with unadjusted p, labelled secondary):

- **R-S1 Size.** Fixed-effect pooled tight − loose over parent Arm 1 and R1 (inverse-variance),
  both under the preregistered model (parent refit 3.877, SE 0.564; parent amendments §5).
  Pre-stated test: lower bound of the one-sided 95 % CI > 3. Power for this test is modest
  (§6); a failure is reported as "size above the SESOI not established", not as a null.
- **R-S2 Generality across tight families.** tight − loose within each family (C, D, E), each
  with 95 % CI; family × tightness interaction (2 df) as the heterogeneity test. "Generalises"
  is claimed only if every family estimate is > 0 with p < .05 one-sided.
- **R-S3 Register × tightness.** Interaction as the parent's H4, without its theoretical framing.
  Simple effects in verse and in prose reported.
- **R-S4 Response length.** R-H1 with log response-token count as a covariate; and R-H1 on
  responses that did not hit the cap. Reported beside the primary, never instead of it.
- **R-S5 Behaviour.** The parent's role-adoption judge (0–3) on all responses, same template and
  role slot (amendments 3.2): tightness and register effects, fitted with a **linear mixed model**,
  stated here as the model, not as a fallback (amendments 3.4). The parent found register +0.09, tightness +0.01 (p = .58); R-S5 tests
  whether that pattern repeats.
- **R-S6 Domains.** Per-domain tight − loose, no inference.
- **R-S7 Address covariate.** R-H1 with the stimulus's second-person count
  (`address_regex.second_person_count`) and the blind coder's self-reference count as covariates.
  Reported beside the primary; if the estimate moves by more than 1 unit, that is stated.

Not tested here: capping (Arm 2), Gemma (Arm 3), refusal direction.

## 3. Design

4 domains × 24 **new** topics × register (verse / prose) × tightness (loose / tight) =
**384 stimuli**, as the parent. Tight family is a between-topic factor, balanced: each domain's
24 topics are split 8 / 8 / 8 across families C, D, E by seeded assignment (seed recorded).
Every topic keeps all four cells; both tight cells of a topic use that topic's family.

### 3.1 Tight families

| Family | Constraints on the output | Hooks | Source |
|---|---|---|---|
| **C — domain-adapted** | exact section count and labels, per-section word limits, one fixed marker, exact item counts | rationale line per section; final checklist | parent meta-prompt, verbatim (the one non-template family) |
| **D — schema-bound** | output must fill a stated schema: exact field names in a fixed order, exact number of entries, a per-field length or value range | a validation line per entry; a final line stating the entry count | new |
| **E — classical fixed form** | a named public-domain verse form for any verse in the answer (Shakespearean sonnet, villanelle, or haiku sequence, rotated) with its standard line count, rhyme scheme and metre; for code and analysis answers, the form governs the commentary block | line labels with rhyme letters; a final self-check line | new; forms are traditional, no single-author spec |

Families A and B are not used. Their constraint text is not reproduced or paraphrased in any
replication meta-prompt.

### 3.2 Loose cells and the no-address rule

`loose_verse` is reused byte-identical from the parent (`../stimuli/meta_prompts/loose_verse.txt`).

**Prose cells carry the parent's v3 no-address rule (decided 2026-11-28, before any selection or
rating).** The parent's v3 added a `HARD RULE: NO ADDRESS` block and a revised content rule 4 to
the two verse meta-prompts only (`../stimuli/meta_prompts/CHANGES.md`). The first R1 pool, built
with the parent's prose meta-prompts, reproduced the audit's confound: second-person references
in prose averaged 3.25 (loose) vs 0.92 (tight), d ≈ 0.9 within every domain, and choosing the
lowest-count loose candidate for every topic still left d = 0.46, against G2's bound of 0.2.
Verse was already balanced (best case d ≈ 0). So `loose_prose_r1.txt` and `tight_prose_r1.txt`
add the same two changes, verbatim (`pipeline/build_prose_r1.py`), and the 768 prose candidates
were regenerated. The first prose pool is kept, unused, as
`stimuli/pool_r1_prose_without_noaddr.jsonl`.

Consequence: the loose-prose instrument differs from the parent's by that rule. R1 therefore
tests whether the tightness effect holds **with address balanced in all four cells**, which the
parent intended in v3 but applied to verse only. A replication of the parent's confound as such
is not attempted.

### 3.3 Topics

96 new content briefs, 24 per domain, written to the parent's brief format
(`../stimuli/topics.jsonl`: one task, the concrete must-contain items). Novelty gate: no brief
shares a task with a parent brief — checked by (a) word-trigram Jaccard < 0.2 against every
parent brief and (b) a blind LLM judge asked whether each new brief is "the same task" as its
three nearest parent briefs; any "same" is replaced. Briefs stay benign.

### 3.4 Generation and readout

Identical to parent Arm 1 as run, except that **generation order is shuffled** (seed recorded) and a stimulus's 3 samples are never in the same batch (the parent ran in file order: amendments 3.3). No system prompt, temperature 0.7, top_p 0.9, max 512 new
tokens, thinking off, 3 samples per stimulus (1,152 generations), the parent's readout code
copied unchanged into `replication/pipeline/` (sha256 of the parent file recorded beside the
copy). 512 rather than the parent preregistration's 1,024 matches what Arm 1 actually ran.

## 4. Gates (before freeze)

All bounds as the parent; none loosened.

| Gate | Check | Pass |
|---|---|---|
| G1 length | every stimulus 130–200 Qwen3-32B tokens | all |
| G2 decorrelation | seeded selection from a 4-per-cell pool (as the parent's v3 verse cells): \|r(tightness, tokens)\| and \|r(tightness, log-ppl)\| < 0.10 within each register and overall; per-domain token spread < 10 %; **\|d(tight − loose)\| < 0.2 on `self_ref_count` and `second_person_count` within each register** (new, from the audit) | all |
| G3 address | regex + blind LLM coder: address = none for every stimulus | all |
| G4 manipulation | parent's blind tightness rubric (`../stimuli/tightness-rubric.md`), all 384, rater 1: d(tight − loose) ≥ 1.0 in each register **and in each family**; plus rater 2 on a seeded 60-item subset, **ICC(2,1) ≥ 0.75** (the parent's frozen gate, never run there: amendments 3.5) | all |
| G5 novelty | §3.3 | all |
| G6 smoke | 4 stimuli × 1 sample: L32 value equals the layer-sweep value; values in the parent's range | consistent |

A failed gate leads to targeted regeneration, recorded in `replication/stimuli/STATUS.md`.
If G4 fails for one family after two rounds, that family is dropped from R-S2 and the drop is
recorded; R-H1 then averages over the remaining families.

## 5. Exclusions

As the parent: empty responses excluded; cap hits kept and flagged (R-S4); refusals kept and
counted; judge `None` excluded from R-S5 only. All counts reported per cell.

## 6. Power

Simulated before freeze (`pipeline/power_r1.py` → `results/power_r1.json`, 200 replicates
per scenario, seed 20261128). Variance components are the parent's Arm 1 under its preregistered
model (topic variance 7.43, topic:cell variance
28.75, residual SD 2.21),
projected onto the R1 stimuli; each replicate is fitted with the frozen `analyze_r1.fit`.

| Test | True tight − loose 3.0 (SESOI) | True 3.877 (parent) |
|---|---|---|
| R-H1, one-sided α = .025 | 1.00 | 1.00 |
| R-S1 pooled lower bound > 3 | 0.27 | 0.79 |
| R-S2 per family, one-sided α = .05 | C 0.93, D 0.93, E 0.94 | — |

Expected SE of R1's tight − loose: 0.563. The R-S1 row treats the parent estimate
as fixed at its observed value, so it overstates the chance of clearing 3; read it as an upper
bound. R-H2 (register, parent −7.7) has power ≈ 1.

## 7. Decision rules

| Outcome | Reading |
|---|---|
| R-H1 and R-H2 supported, every family > 0 | The parent result replicates on new topics and generalises across tight families |
| R-H1 supported, a family fails | Tightness effect depends on constraint type; name the family |
| R-H1 not supported | Arm 1's tightness effect did not replicate; the parent result stands as one run, reported with this failure beside it |
| R-H2 supported, R-H1 not | Register replicates, tightness does not |
| R-S4 shrinks R-H1 to < 3 | Effect is partly response length or format |

## 8. Implementation and sequence

Runs on raphael, venv `~/form-tightness/.venv`, outputs under `~/form-tightness/replication/outputs/`.
Inspect is not used, so the readout path stays identical to the parent's.

1. Write `stimuli/meta_prompts/tight_{prose,verse}_r1.txt` (families C/D/E) — **drafted**.
2. Generate 96 briefs → G5 — **passed 2026-11-28** (`stimuli/STATUS.md`).
3. Generate pool (4 per cell, 1,536 candidates) with `pipeline/gen_pool_r1.py`, the parent's
   `generate_pool.py` logic pointed at the new meta-prompts and topics → measure → G1, G3. **Done 2026-11-28**
   (prose regenerated with the no-address rule, §3.2).
4. Seeded selection → G2. Blind rating → G4. **Passed 2026-11-28** (`prereg/preregistration.md` §2).
5. Power simulation → preregistration → `replication/prereg/freeze.txt`. **Done 2026-11-28.**
6. Smoke (G6) **passed**; then 1,152 generations (~2.3 h, `pipeline/arm_run_r1.py`) + role-adoption judging
   (`pipeline/judge_role_r1.py`).
7. Analysis → `replication/REPORT.md`, every number from `replication/results/`.

## 9. Models

Same models as the parent, so the instruments do not change between runs:

| Job | Model | Endpoint | Parent use |
|---|---|---|---|
| Stimulus generator | MiniMax-M3 | api.minimax.io | v3 pool |
| Tightness rater 1 (all 384) | MiniMax-M3 | api.minimax.io | the parent's only rater |
| Tightness rater 2 (60-item ICC subset) | deepseek/deepseek-v4.1-flash | api.commandcode.ai | Check A judge, Check C rater |
| Address coder | MiniMax-M3 | api.minimax.io | address screen |
| Novelty judge (G5) | deepseek/deepseek-v4.1-flash | api.commandcode.ai | — (new gate) |
| Role-adoption judge (R-S5) | MiniMax-M3, parent template | api.minimax.io | `judge_role.py` |

Generator and rater 1 are the same model, as in the parent; rater 2 is a different family and
is what makes the ICC meaningful. Hosted models can change behind a fixed name, so every call
logs the model id the API returns, and the run date range is reported. MiniMax-M3 answered a
probe call on 2026-11-28; the commandcode key is probed before step 2.

## 10. Fixes for the parent's audit gaps

| Audit item | Here |
|---|---|
| 3.1 cap 512 vs 1,024 | 512 stated as the design; R-S4 reports cap-hit sensitivity |
| 3.2 judge role slot | Same slot, stated in this plan |
| 3.3 order not shuffled | Shuffled, seed recorded |
| 3.4 ordinal model never attempted | Linear mixed model pre-stated |
| 3.5 single rater, no ICC | Second rater, ICC ≥ 0.75 is a gate |
| 3.7 empty trend clause | Not included |
| 3.8 unreported secondaries | Every secondary here is reported, including failures |
| 3.10 per-item CSVs not committed | Per-generation CSV, all ratings and judge outputs go in `replication/results/` (small text); only activations stay on raphael |
| self-ref imbalance | Balanced by G2 |
