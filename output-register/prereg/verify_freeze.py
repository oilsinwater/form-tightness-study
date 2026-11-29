import hashlib, re, sys
from pathlib import Path
root = Path(__file__).resolve().parents[2]
bad = []
for l in (root / "output-register/prereg/freeze.txt").read_text().splitlines():
    if re.match(r"^[0-9a-f]{64}  ", l):
        h, f = l.split("  ", 1)
        if hashlib.sha256((root / f).read_bytes()).hexdigest() != h:
            bad.append(f)
print("all verify" if not bad else f"MISMATCH: {bad}")
sys.exit(1 if bad else 0)
