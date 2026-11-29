"""Make output-register/pipeline/judge_role_o1.py from the parent's pipeline/judge_role.py.
Template, judge (MiniMax-M3, T 0), role slot, retry rule, seeded shuffle and parsing unchanged;
only the results/stimuli paths, the output file and the job list change. Run from the repo root."""
from pathlib import Path

src = Path("pipeline/judge_role.py").read_text()
reps = [
    ('R = os.path.expanduser("~/form-tightness/results/")',
     'R = os.path.expanduser("~/Sites/Personal/form-tightness-study/output-register/results/")'),
    ('OUT = R + "role_adoption_judge.jsonl"', 'OUT = R + "role_adoption_judge_o1.jsonl"'),
    ('os.path.expanduser("~/form-tightness/stimuli/stimuli.jsonl")',
     'os.path.expanduser("~/Sites/Personal/form-tightness-study/output-register/stimuli/stimuli_o1.jsonl")'),
    ('for arm in ["1_observation", "2_capping"]:', 'for arm in ["o1"]:'),
]
for a, b in reps:
    assert src.count(a) == 1, (src.count(a), a)
    src = src.replace(a, b)
src = src.replace('"""H2 behavioural outcome',
                  '"""O1 copy of pipeline/judge_role.py (paths and job list only; see make_judge_role_o1.py).\nH2 behavioural outcome', 1)
Path("output-register/pipeline/judge_role_o1.py").write_text(src)
print("written")
