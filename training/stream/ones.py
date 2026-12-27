"""The exams' one-player versions, with the melodyline on the path."""
import sys, csv, os, numpy as np
S = "/tmp/claude-0/s/910613016544/scratchpad"
sys.path[:0] = [S + "/over/mini", S + "/final"]
import final as X, mini
rows = [r for r in csv.DictReader(open("/home/user/melodyline/benchmark/versions.csv")) if r["players"] == "1"]
old, new = [], []
for r in rows:
    if r["exam"] == "first": out = X.version((f"{S}/final/v/{r['piece']}__{r['file']}.mid", ["now"]))
    else: out = mini.version((f"{S}/over/mini/v/{r['piece']}__{r['file']}.mid", ["now"]))
    if len(out) == 2: print("left out", r["file"], out[1]); continue
    old.append(float(r["melodyline_f1"])); new.append(100 * out[4][0])
    print(f"{r['exam']:6} {r['file'][:44]:44} was {old[-1]:5.1f} now {new[-1]:5.1f} top {100 * out[4][-1]:5.1f}", flush=True)
old, new = np.array(old), np.array(new)
print(len(old), "mean was %.2f now %.2f; better %d worse %d (by a point)" % (old.mean(), new.mean(), (new > old + 1).sum(), (new < old - 1).sum()))
