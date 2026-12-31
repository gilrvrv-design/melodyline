"""The table: show.py out.json"""
import json, sys
import numpy as np
A = json.load(open(sys.argv[1])); names = [k for k in A[0] if k not in ("kind", "work")]; kinds = sorted({o["kind"] for o in A})
def boot(d):
    r = np.random.default_rng(0); d = np.asarray(d); return np.percentile(d[r.integers(0, len(d), (10000, len(d)))].mean(1), [2.5, 97.5])
print(f"{'':20}" + "".join(f"{k[:16] + ' ' + str(sum(o['kind'] == k for o in A)):>34}" for k in kinds))
for n in names:
    row = f"{n:20}"
    for k in kinds:
        K = [o for o in A if o["kind"] == k]; v = 100 * np.mean([o[n] for o in K])
        if n in ("alone", "control"): row += f"{v:34.2f}"
        else: d = 100 * np.array([o[n] - o["control"] for o in K]); lo, hi = boot(d); row += f"{v:10.2f} {d.mean():+6.2f} ({lo:+5.2f} to {hi:+5.2f})"
    print(row)
