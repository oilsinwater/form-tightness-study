"""Make replication/pipeline/rate_tightness_r1.py from the parent's stimuli/rate_tightness.py.

Only three changes, each an exact string replacement checked to occur once:
  1. the text-hash sidecar is written next to --out, not into the parent's stimuli/ folder
     (the parent writes stimuli/rated_prompt_sha.json, which would overwrite its own record);
  2. --base-url and --key-name arguments, so the same rater runs against a second endpoint
     (DeepSeek via commandcode for the ICC subset); defaults are the parent's MiniMax values;
  3. reports and summaries name the endpoint actually used.
Rubric, prompt, seed, temperature, schema, parsing and the d statistic are untouched.
Run from the repo root.
"""
from pathlib import Path

src = Path("stimuli/rate_tightness.py").read_text()
reps = [
    ('    shap = HERE / "rated_prompt_sha.json"',
     '    shap = Path(args.out).with_name(Path(args.out).stem + "_prompt_sha.json")'),
    ('    ap.add_argument("--model", default=RATER_MODEL)\n',
     '    ap.add_argument("--model", default=RATER_MODEL)\n'
     '    ap.add_argument("--base-url", default=BASE_URL)\n'
     '    ap.add_argument("--key-name", default=API_KEY_NAME)\n'),
    ('    client = OpenAI(base_url=BASE_URL, api_key=load_api_key())',
     '    client = OpenAI(base_url=args.base_url, api_key=load_api_key(args.key_name))'),
    ('"endpoint": BASE_URL,', '"endpoint": args.base_url,'),
    ("via `{BASE_URL}`", "via `{args.base_url}`"),
]
for a, b in reps:
    assert src.count(a) == 1, (src.count(a), a)
    src = src.replace(a, b)
src = src.replace('"""rate_tightness.py (v3)',
                  '"""rate_tightness_r1.py: the parent\'s rate_tightness.py (v3) with the three R1 changes listed in\n'
                  'replication/pipeline/make_rate_tightness_r1.py (sidecar path, --base-url/--key-name, endpoint in reports).\n\n'
                  'rate_tightness.py (v3)', 1)
Path("replication/pipeline/rate_tightness_r1.py").write_text(src)
print("written")
