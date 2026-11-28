"""Recompute Arms 1-2 from files in this repository and compare with the committed results.

pipeline/analyze_arms.py is the analysis as run (the host copy differs only in writing the
same two paths as absolute /home/raphael/... strings); it reads from ~/form-tightness/.
This wrapper runs it unchanged except for those two path constants, pointed at a temporary
directory holding the repo's copies of its inputs:

  stimuli/stimuli.jsonl              (frozen, sha256 in prereg/freeze.txt)
  results/arm_1_observation.csv      (Arm 1 per-generation projections)
  results/arm_2_capping.csv          (Arm 2 per-generation projections)
  results/tightness_ratings_v3.csv   (final 384-item ratings; analyze_arms.py reads it as
                                      tightness_ratings.csv. stimuli/tightness_ratings.csv
                                      is the freeze-time snapshot and is not used)

Exit 0 and "MATCH" when the recomputed JSON equals results/analysis_arms12.json.
Needs pandas, numpy, scipy, statsmodels.
"""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST_PATHS = 'R=os.path.expanduser("~/form-tightness/results/"); S=os.path.expanduser("~/form-tightness/stimuli/")'

src = open(os.path.join(ROOT, "pipeline", "analyze_arms.py")).read()
if HOST_PATHS not in src:
    sys.exit("analyze_arms.py path line changed; update this wrapper")

with tempfile.TemporaryDirectory() as d:
    d = d + "/"
    shutil.copy(os.path.join(ROOT, "stimuli", "stimuli.jsonl"), d)
    for f in ("arm_1_observation.csv", "arm_2_capping.csv"):
        shutil.copy(os.path.join(ROOT, "results", f), d)
    shutil.copy(os.path.join(ROOT, "results", "tightness_ratings_v3.csv"), d + "tightness_ratings.csv")
    open(d + "analyze_arms.py", "w").write(src.replace(HOST_PATHS, f'R="{d}"; S="{d}"'))
    subprocess.run([sys.executable, d + "analyze_arms.py"], check=True, stdout=subprocess.DEVNULL)
    got = json.load(open(d + "analysis_arms12.json"))

want = json.load(open(os.path.join(ROOT, "results", "analysis_arms12.json")))
diff = sorted(k for k in set(got) | set(want) if got.get(k) != want.get(k))
if diff:
    print("MISMATCH:", diff)
    sys.exit(1)
print(f"MATCH: {len(want)} keys; H1 tight - loose = {got['H1_main_tight_minus_loose']['est']}")
