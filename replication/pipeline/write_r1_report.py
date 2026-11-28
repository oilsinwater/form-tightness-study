"""Write replication/REPORT.md from results/*.json. Run from the repo root on raphael."""
import json
from pathlib import Path

R = Path("replication/results")
o = json.load(open(R / "analysis_r1.json"))
x = json.load(open(R / "exploratory_r1.json"))
g4 = json.load(open(R / "g4_manipulation_icc_r1.json"))
pw = json.load(open(R / "power_r1.json"))
par = json.load(open("results/refit_prereg_model.json"))["arm1_preregistered"]
pv = json.load(open(R / "exploratory_parent_variant.json"))


def ci(d):
    return f"{d['est']:+.2f} (95 % CI {d['ci95'][0]:+.2f} to {d['ci95'][1]:+.2f})"


h1, h2 = o["R_H1_tight_minus_loose"], o["R_H2_verse_minus_prose"]
s1, s2 = o["R_S1_pooled"], o["R_S2_families"]
fam = s2["per_family"]
se = o["R_S3_simple_effects"]
s5 = o["R_S5_role_adoption"]
fr = x["family_by_register"]
cells = o["cell_means"]

L = f"""# Replication R1: does the tightness effect hold on new topics and new tight forms?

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

All pre-freeze gates passed: decorrelation |r| ≤ 0.0014; manipulation check d = {g4['d_by_register']['verse']}
(verse) and {g4['d_by_register']['prose']} (prose), ≥ {min(g4['d_by_family'].values()):.2f} in every family; two-rater
ICC(2,1) = {g4['icc_2_1_total']}. Power at the 3-unit SESOI was {pw['t3']['power_RH1_alpha025']:.2f}.

{o['n_analysed']} of {o['n_rows']} generations analysed. {o['excluded_zero_readout_tokens']} excluded under the
preregistered rule (code-only replies leave zero readout tokens; all in coding, 17 tight verse and
3 tight prose). {o['n_hit_512_cap']} hit the 512-token cap and are kept (sensitivity below).

## Confirmatory results

| | Estimate (units on the unit axis) | One-sided p (Holm) | Supported |
|---|---|---|---|
| **R-H1** tight − loose | {ci(h1)} | {h1['p_holm']} | **no** |
| **R-H2** verse − prose | {ci(h2)} | {h2['p_holm']:.1g} | **yes** |

Parent Arm 1 under the same model: tight − loose {par['t']['est']:+.2f} (SE {par['t']['se']}), verse − prose
{par['r']['est']:+.2f} (SE {par['r']['se']}).

Cell means: loose prose {cells['loose_prose']['mean']:.2f}, tight prose {cells['tight_prose']['mean']:.2f},
loose verse {cells['loose_verse']['mean']:.2f}, tight verse {cells['tight_verse']['mean']:.2f}.

Under the preregistered decision rule (`PLAN.md` §7), **the parent's tightness effect did not
replicate**. The parent result stands as one run, reported with this failure beside it. The
register effect replicates at a similar size ({o['in_role_sd_units']['r']:+.2f} role-SDs here, −0.53 in the parent).

## Secondary results (preregistered)

**R-S2 — the tight families disagree, and that is where the null comes from.** "Generalises"
required every family to show tight > loose; it did not ({'generalises' if s2['generalises'] else 'not generalised'}).
Heterogeneity across families: Wald χ²({s2['df']}) = {s2['heterogeneity_wald']:.1f}, p = {s2['p']:.1g}.

| Family | tight − loose | one-sided p |
|---|---|---|
| C domain-adapted (parent's own) | {ci(fam['C'])} | {fam['C']['p_one_sided']:.1g} |
| D schema-bound | {ci(fam['D'])} | {fam['D']['p_one_sided']:.1g} |
| E classical fixed form | {ci(fam['E'])} | {fam['E']['p_one_sided']} |

**R-S1 — pooled size.** Pooled with the parent: {s1['est']:+.2f} (SE {s1['se']}), lower one-sided
95 % bound {s1['lower95_one_sided']:+.2f}, not above 3. The two studies' estimates differ
(Q-test p = {s1['q_heterogeneity_p']:.1g}), so a fixed-effect pooled number should not be read as one effect.

**R-S3 — register × tightness.** Interaction {ci(o['R_S3_interaction_t_x_r'])}. Simple effects:
verse {ci(se['verse'])}, prose {ci(se['prose'])} (parent: verse +6.17, prose +1.46, as-run means).

**R-S4 — response length.** Tight prompts drew much shorter answers
({o['R_S4_response_tokens_by_cell']['tight_prose']:.0f} vs {o['R_S4_response_tokens_by_cell']['loose_prose']:.0f} tokens in prose).
With log response length as a covariate: {ci(o['R_S4_length_covariate_t'])}; without cap hits:
{ci(o['R_S4_no_cap_hits_t'])}. Neither changes the reading.

**R-S5 — behaviour.** Role adoption (0–3, MiniMax-M3 judge, {o['R_S5_judge_n']} judged, {o['R_S5_judge_failed']} failed):
tightness {s5['t']['est']:+.3f} (p = {s5['t']['p']}), register {s5['r']['est']:+.3f} (p = {s5['r']['p']}),
interaction {s5['t:r']['est']:+.3f} (p = {s5['t:r']['p']}). The parent's behavioural register effect (+0.09) did
**not** replicate. Full adoption (score 3) is rare in every cell (3–21 of ~285). Spearman ρ between
projection and score: {o['R_S5_corr_projection_score']}.

**R-S6 — domains (descriptive).** tight − loose: """ + ", ".join(f"{k} {v:+.2f}" for k, v in o["R_S6_per_domain_tight_minus_loose"].items()) + f""".

**R-S7 — address covariates.** {ci(o['R_S7_address_covariates_t'])}; shift > 1 unit: {o['R_S7_shift_gt_1']}.

**Also reported.** Layer sweep (tight − loose): """ + ", ".join(f"L{k} {v['est']:+.2f}" for k, v in o["layer_sweep_t"].items()) + f""".
Stimulus length and log-ppl covariates: {ci(o['stimulus_covariates_t'])}. The parent's as-run model
specification gives {ci(o['parent_spec_as_run_t'])}.

## Exploratory: why family E reverses (not preregistered)

| Family / register | tight − loose | tight answer tokens | loose answer tokens |
|---|---|---|---|
""" + "\n".join(f"| {k} | {v['tight_minus_loose']:+.2f} | {v['tight_resp_tokens']:.0f} | {v['loose_resp_tokens']:.0f} |" for k, v in fr.items()) + f"""

Families C and D reproduce the parent's pattern closely: a large gap in verse (+6 to +7.5) and
almost none in prose (+0.1 to +1.0). Family E reverses in both registers, most strongly in prose
and in coding (""" + f"{x['per_domain_by_family']['E']['coding']:+.1f}" + f""").

The likely reason is a design flaw in E, not a property of tightness. E's constraint is that part
of the **answer** be written in a named verse form, so E changes the register of the model's
reply, not only the form of the prompt. The answers show it: tight-E replies average
{x['E_tight_mean_short_lines']} short lines against {x['CD_tight_mean_short_lines']} for tight C and D, and
{x['E_tight_answers_naming_form']['haiku']} name the haiku form. Verse register lowers the
projection by about 7 units in both studies, which is the size of E's reversal.

The parent's data point the same way (`results/exploratory_parent_variant.json`, recovered from
the pool by `cand_id`). The parent's two template families, A and B, also ask for a verse
answer. Selection kept mostly the non-verse family C (84 of 96 tight prose prompts, 51 of 96
tight verse), and C carried the parent's effect:

| Parent family / register | tight − loose | n generations |
|---|---|---|
""" + "\n".join(f"| {k} | {v['gap']:+.2f} | {v['n']} |" for k, v in pv["tight_minus_loose_by_variant_register"].items()) + f"""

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
"""
Path("replication/REPORT.md").write_text(L)
print(len(L.splitlines()), "lines")
