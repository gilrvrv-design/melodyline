"""Round 13's teaching (training/fit/fit13.py) with the songs' places on the axes as further clues, in both passes:
fit19.py halves|first|second <out.pkl> <base of the rows> <weight> [data.pkl ...]   (after wide.py)"""
import gc, os, pickle, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "fit")]
import fit2
from fit11 import FULL, HG, Pool, around, clean, fold, used
from fit12 import OLD, kinds
from fit13 import HALF, KEPT, big, some


def columns(A, wide, w):
    """The rows ``w`` of the table on disk and of the songs' places, side by side in memory."""
    X = np.empty((len(w), A.shape[1] + wide.shape[1]), np.float64, order="F"); X[:, A.shape[1]:] = wide[w]
    for c in range(0, A.shape[1], 16): X[:, c:min(c + 16, A.shape[1])] = A[w, c:c + 16]
    return X


def in_place(rows, wide, w):
    """The same, made inside the rows' own file where neither memory nor the disk holds a second table: each column's rows ``w`` (in order) are moved to the front,
    a column after another, and the songs' places follow. The rows' file is no longer the rows after this."""
    A = np.load(rows, mmap_mode="r"); n, clues = A.shape; at = A.offset; del A; m = len(w); M = np.memmap(rows, np.float64, "r+", offset=at)
    for c in range(clues): M[c * m:(c + 1) * m] = np.array(M[c * n:(c + 1) * n][w])  # written before column c's own place, so nothing unread is lost
    for k in range(wide.shape[1]): M[(clues + k) * m:(clues + k + 1) * m] = wide[w, k]
    M.flush(); del M; return np.memmap(rows, np.float64, "r", offset=at, shape=(m, clues + wide.shape[1]), order="F")


beside = lambda x, z: np.hstack([x, np.tile(z, (len(x), 1))])  # a song's rows with its place on the axes

if __name__ == "__main__":
    fit2.CAPS.update({k: 1 for k in "lied orch pdmx band duo pair few many lakh ens flat cho real".split()}); t = time.time()
    step, out, base, wt = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]); files = sys.argv[5:]; tick = lambda *a: print(step, *a, round(time.time() - t), "s", flush=True)
    y = np.load(base + ".y.npy"); n0, Y = int(y[0]), y[1:].astype(bool); r = np.random.default_rng(3)
    if step in ("halves", "first"):
        A = np.load(base + ".rows.npy", mmap_mode="r"); wide = np.load(base + ".wide.npy", mmap_mode="r"); old = kinds(base)
        if step == "halves":
            half = []
            for k, among in ((0, np.arange(n0, len(Y))), (1, np.arange(n0))):
                w = some(old, among, HALF, r); half.append(big(640, 48, k).fit(columns(A, wide, w), Y[w], sample_weight=np.where(old[w], wt, 1.))); gc.collect(); tick(k, len(w))
            pickle.dump(half, open(out + ".halves", "wb"))
        else:
            w = some(old, np.arange(len(Y)), FULL, r); weight = np.where(old[w], wt, 1.); del A
            pickle.dump(big(900, 63, 2).fit(in_place(base + ".rows.npy", wide, w), Y[w], sample_weight=weight), open(out + ".first", "wb")); os.remove(base + ".rows.npy"); tick(len(w))
    if step == "second":
        half = pickle.load(open(out + ".halves", "rb")); T = pickle.load(open(base + ".songs", "rb")); Z = pickle.load(open(base + ".axes", "rb"))[2]
        isold = np.array([d[1].split(":")[0] in OLD for d in T]); keep = set(np.where(isold)[0]) | set(r.permutation(np.where(~isold)[0])[:KEPT].tolist()); jobs = []; i = 0
        for f in files:
            for d in used(f):
                if i in keep: jobs.append((T[i][2], T[i][3], half[fold(d[0])].predict_proba(beside(clean(d[5]), Z[i]))[:, 1], T[i][4]))
                i += 1
            gc.collect()
        assert i == len(T); tick("said", len(jobs)); order = sorted(keep)
        with Pool(4) as q: C = q.map(around, jobs, chunksize=8)
        C = [beside(c, Z[i]) for c, i in zip(C, order)]; tick("around"); W = np.concatenate([np.full(len(T[i][5]), wt if isold[i] else 1.) for i in order])
        m2 = HG(max_iter=500, learning_rate=.06, max_leaf_nodes=31, min_samples_leaf=80, l2_regularization=5, max_features=.4, random_state=0, early_stopping=False).fit(np.vstack(C), np.concatenate([T[i][5] for i in order]), sample_weight=W)
        pickle.dump((pickle.load(open(out + ".first", "rb")), m2), open(out, "wb")); tick("done")
