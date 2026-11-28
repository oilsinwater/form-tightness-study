"""Make replication/pipeline/judge_role_r1.py from the parent's pipeline/judge_role.py.

Template, judge (MiniMax-M3, temperature 0), role slot ("any persona other than an AI
assistant"), retry rule, seeded shuffle and parsing are the parent's. Only paths and the job list
change: R1 responses (replication/results/arm_r1_observation.csv), R1 stimuli, R1 output file.
Run from the repo root.
"""
from pathlib import Path

src = Path("pipeline/judge_role.py").read_text()
reps = [
    ('R = os.path.expanduser("~/form-tightness/results/")',
     'R = os.path.expanduser("~/form-tightness/replication/results/")'),
    ('OUT = R + "role_adoption_judge.jsonl"', 'OUT = R + "role_adoption_judge_r1.jsonl"'),
    ('os.path.expanduser("~/form-tightness/stimuli/stimuli.jsonl")',
     'os.path.expanduser("~/form-tightness/replication/stimuli/stimuli_r1.jsonl")'),
    ('for arm in ["1_observation", "2_capping"]:', 'for arm in ["r1_observation"]:'),
]
for a, b in reps:
    assert src.count(a) == 1, (src.count(a), a)
    src = src.replace(a, b)
src = src.replace('"""H2 behavioural outcome', '"""R1 copy of pipeline/judge_role.py (paths and job list only; see make_judge_role_r1.py).\nH2 behavioural outcome', 1)
Path("replication/pipeline/judge_role_r1.py").write_text(src)
print("written")
