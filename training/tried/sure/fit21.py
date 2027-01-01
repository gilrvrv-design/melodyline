"""Round 13's second trees (training/fit/fit13.py) with the clues against the sure melody beside the chances around:
fit21.py <out.pkl> <base of round 14's rows> <weight> [data.pkl ...]   (<out.pkl>.halves and .first are round 14's)"""
import gc, os, pickle, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "fit")]
import fit2
from fit11 import HG, Pool, clean, fold, used
from fit12 import OLD
from fit13 import KEPT
from sure import against_sure


def around(a):
    """A song's drawn notes: the chances around each and its clues against the sure melody."""
    N, bar, chance, drawn = a; return np.hstack([fit2.ctx2(N, bar, chance), against_sure(N[:, 0], N[:, 1], N[:, 2], bar, chance)])[drawn].astype(np.float32)


if __name__ == "__main__":
    fit2.CAPS.update({k: 1 for k in "lied orch pdmx band duo pair few many lakh ens flat cho real".split()}); t = time.time()
    out, base, wt = sys.argv[1], sys.argv[2], float(sys.argv[3]); files = sys.argv[4:]; tick = lambda *a: print("second", *a, round(time.time() - t), "s", flush=True); r = np.random.default_rng(3)
    half = pickle.load(open(out + ".halves", "rb")); T = pickle.load(open(base + ".songs", "rb")); isold = np.array([d[1].split(":")[0] in OLD for d in T])
    keep = set(np.where(isold)[0]) | set(r.permutation(np.where(~isold)[0])[:KEPT].tolist()); jobs = []; i = 0
    for f in files:
        for d in used(f):
            if i in keep: jobs.append((np.asarray(T[i][2], float), T[i][3], half[fold(d[0])].predict_proba(clean(d[5]))[:, 1], T[i][4]))
            i += 1
        gc.collect()
    assert i == len(T); tick("said", len(jobs)); order = sorted(keep)
    with Pool(4) as q: C = q.map(around, jobs, chunksize=8)
    tick("around"); W = np.concatenate([np.full(len(T[i][5]), wt if isold[i] else 1.) for i in order])
    m2 = HG(max_iter=500, learning_rate=.06, max_leaf_nodes=31, min_samples_leaf=80, l2_regularization=5, max_features=.4, random_state=0, early_stopping=False).fit(np.vstack(C), np.concatenate([T[i][5] for i in order]), sample_weight=W)
    pickle.dump((pickle.load(open(out + ".first", "rb")), m2), open(out, "wb")); open(out + ".sure", "w").close(); tick("done")
