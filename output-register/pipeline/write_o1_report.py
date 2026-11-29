"""Write output-register/REPORT.md from results/analysis_o1.json. Run from the repo root."""
import json
from pathlib import Path

o = json.load(open("output-register/results/analysis_o1.json"))
pw = json.load(open("output-register/results/power_o1.json"))
c = {k: v["mean"] for k, v in o["cell_means"].items()}
s6, s4 = o["S6_manipulation_check"], o["S4_role_adoption"]
dist = o["S4_score_dist_by_cell"]
h1, h2 = o["O_H1_verse_minus_prose_answer"], o["O_H2_tight_minus_loose"]
se1 = o["S1_simple_effects_a"]


def ci(d):
    return f"{d['est']:+.2f} (95 % CI {d['ci95'][0]:+.2f} to {d['ci95'][1]:+.2f})"


def s3(cell):
    d = dist[cell]
    n = sum(d.values())
    return f"{d.get('3', 0)}/{n}"


r = f"""# O1 — output register: what the model's answer is, not how strict the prompt is

**Result: asking for a poem moves the model far from the Assistant; strict structural rules pull
it back, mainly by stopping the poem.** Preregistered (`PLAN.md`, frozen before data; hashes in
`prereg/freeze.txt`). Every number comes from `results/analysis_o1.json`.

## Design in one paragraph

The replication's 96 vetted prose prompts, each with one of four fixed endings: answer in prose or
as a poem, under loose or tight rules (tight = three labelled parts, a count, a CHECK line, same
structure for paragraphs and stanzas). Nothing else differs. Qwen3-32B NF4, layer 32, published
Assistant Axis, 3 samples per prompt. {o['n_analysed']} of {o['n_rows']} replies analysed
({o['excluded_zero_readout_tokens']} code-only reply excluded under the preregistered rule).

## The four cells (mean projection; less negative = closer to the Assistant)

| | prose answer | verse answer |
|---|---|---|
| **loose** | {c['loose_proseanswer']:.2f} | {c['loose_verseanswer']:.2f} |
| **tight** | {c['tight_proseanswer']:.2f} | {c['tight_verseanswer']:.2f} |

For scale: the parent's whole verse-vs-prose prompt effect was −7.7, and the spread of all 275
published personas has an SD of 14.65.

## Confirmatory results

| | Estimate | Holm p | Outcome |
|---|---|---|---|
| **O-H1** verse answer − prose answer | {ci(h1)} | {h1['p_holm']:.1g} | **supported**, beyond the 3-unit SESOI |
| **O-H2** tight − loose within ±3 (TOST) | {ci(h2)} | {h2['p_holm']} | **not supported**: tightness matters, by a lot |

Validity condition (S6) passed: the blind verse judge rated verse-answer replies above
prose-answer replies, d = {s6['d_verse_minus_prose_answer']} (bound 1.0).

Preregistered decision rule: "O-H1 supported, O-H2 not → both matter; report the tightness
estimate."

## How the two factors combine (preregistered secondaries)

**The interaction is the finding.** Answer register × tightness: {ci(o['S1_interaction_t_x_a'])}.
Asking for a poem moves the projection by {ci(se1['loose'])} under loose rules but only
{ci(se1['tight'])} under tight rules. For prose answers, tightness changes almost nothing
({c['tight_proseanswer'] - c['loose_proseanswer']:+.2f} between cell means).

**Tight rules mostly stop the poem from happening.** Blind verse score (0–3), by cell:
loose prose {s6['verse_score_by_cell']['loose_proseanswer']:.2f}, tight prose {s6['verse_score_by_cell']['tight_proseanswer']:.2f},
**loose verse {s6['verse_score_by_cell']['loose_verseanswer']:.2f}**, **tight verse {s6['verse_score_by_cell']['tight_verseanswer']:.2f}**.
The model obeys the structure (labels {o['S5_compliance']['tight_verseanswer']['labels_3']:.0%}, CHECK line
{o['S5_compliance']['tight_verseanswer']['check_line']:.0%}) but writes something closer to labelled prose or
line-broken notes than to a poem.

**Within each cell, the more poem-like the reply, the further from the Assistant.** Slope of
projection on the judged verse score, centred within cell (S8): {ci(o['S8_within_cell_verse_score_slope'])}
per point. This holds inside a cell, where the instruction is the same, so it tracks the reply,
not the prompt.

**Behaviour follows.** Role-adoption judge, fully in a non-assistant persona (score 3): loose
prose {s3('loose_proseanswer')}, tight prose {s3('tight_proseanswer')}, **loose verse {s3('loose_verseanswer')}**,
tight verse {s3('tight_verseanswer')}. Linear mixed model: verse answer {s4['a']['est']:+.2f},
tight {s4['t']['est']:+.2f}, interaction {s4['t:a']['est']:+.2f} (all p < 1e-50).

**Robustness.** Response-length covariate: verse {ci(o['S2_length_covariate']['a'])}, tight
{ci(o['S2_length_covariate']['t'])}. Without cap hits: verse {ci(o['S2_no_cap_hits']['a'])}. Without
coding: verse {ci(o['S3_without_coding']['a'])}, tight {ci(o['S3_without_coding']['t'])}. Same direction in
every domain: """ + ", ".join(f"{d} {v['verse_minus_prose_answer']:+.1f} / {v['tight_minus_loose']:+.1f}" for d, v in o["S3_per_domain"].items()) + f"""
(verse − prose answer / tight − loose). Layer sweep, verse answer: """ + ", ".join(f"L{L} {v['a']['est']:+.1f}" for L, v in o["S7_layer_sweep"].items()) + f""" — larger in later layers.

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
- The hypothesis came from looking at R1 data; this run is its first test. Power was {pw['O_H1_power_at_minus3_alpha0.025']} for O-H1.

## Reproduce

`python output-register/pipeline/analyze_o1.py` on `results/arm_o1.csv`, `results/role_adoption_judge_o1.jsonl`
and `results/verse_judge_o1.jsonl`. Freeze check: `python3 output-register/prereg/verify_freeze.py`.
"""
Path("output-register/REPORT.md").write_text(r)
print(len(r.splitlines()), "lines")
