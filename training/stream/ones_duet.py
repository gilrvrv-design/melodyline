"""The exams' one-player versions through Duet's first model (scratchpad/duetshim)."""
import sys, csv, numpy as np
S = "/tmp/claude-0/s/910613016544/scratchpad"
sys.path.insert(0, S + "/duetshim"); import melodyline.finder, melodyline.trees  # before final.py puts the repository first
assert melodyline.__version__ == "duet"
sys.path[:0] = [S + "/over/mini", S + "/final"]
import final as X, mini
assert X.F.__file__.startswith(S + "/duetshim")
T = [S + "/duetshim/melodyline/trees.npz"]
rows = [r for r in csv.DictReader(open("/home/user/melodyline/benchmark/versions.csv")) if r["players"] == "1"]
old, new = [], []
for r in rows:
    out = (X.version if r["exam"] == "first" else mini.version)((f"{S}/{'final' if r['exam']=='first' else 'over/mini'}/v/{r['piece']}__{r['file']}.mid", T))
    old.append(float(r["melodyline_f1"])); new.append(100 * out[4][0])
    print(f"{r['file'][:44]:44} 1.3.0 {old[-1]:5.1f} duet {new[-1]:5.1f}", flush=True)
print(len(old), "mean 1.3.0 %.2f duet %.2f" % (np.mean(old), np.mean(new)))
