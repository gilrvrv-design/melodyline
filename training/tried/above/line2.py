"""The line trees taught only from versions whose parts move together (the melody's onsets are shared by most other parts)."""
import sys, pickle, collections, numpy as np
sys.path.insert(0, "/tmp/claude-0/s/910613016544/scratchpad/fix"); import line
from multiprocessing import Pool
def together(d):
    f, sid, kind, N, y, bar = d; N = N.astype(float); u, p = np.unique(N[:, 4], return_inverse=True)
    if len(u) < 3 or (y == 1).sum() < 20: return 0.
    on = [set(np.round(N[p == k, 0] * 8).astype(int)) for k in range(len(u))]; m = np.round(N[y == 1, 0] * 8).astype(int); mp = set(p[y == 1])
    oth = [on[k] for k in range(len(u)) if k not in mp or len(mp) > 1]
    return float(np.mean([np.mean([t in o for o in oth]) for t in m])) if oth else 0.
def job(a):
    k, d = a; t = together(d); return (line.rows(k, d), d[2].split(":")[0]) if t >= .6 else (None, d[2].split(":")[0])
if __name__ == "__main__":
    from sklearn.ensemble import HistGradientBoostingClassifier as H
    D = pickle.load(open(sys.argv[1], "rb"))
    with Pool(3) as pool: R = pool.map(job, list(enumerate(D)), chunksize=50)
    print("versions moving together, by kind:", collections.Counter(k for r, k in R if r).most_common(), "of", len(D))
    R = [r for r, k in R if r]; L = [r for r in R if not r[0]]; X = np.concatenate([r[1] for r in L]); y = np.concatenate([r[2] for r in L])
    pickle.dump(H(max_iter=300, random_state=0, early_stopping=False).fit(X, y), open(sys.argv[2], "wb")); print(X.shape)
