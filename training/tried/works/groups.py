"""The groups made by the score, and their detector: groups.py <pool folder of the clusters trial> <out folder>
Writes, for the clusters trial's fit.py (around, second, test): cluster.pkl, rows.pkl, sorter.pkl and each group's first trees on either half."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "clusters"))
from fit import SMALL, keep, load, picture, trees
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.mixture import GaussianMixture

START, MOVED, ROUNDS = 4, 0.02, 6


def quick(X, y):
    return HistGradientBoostingClassifier(max_iter=100, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=1.0, early_stopping=False, random_state=0).fit(X, y)


def losses(X, y, rec, half, c, files):
    """Each file's mean log loss under each open group's trees of the half that did not see it; a closed group is left at infinity."""
    L = np.full((files, c.max() + 1), np.inf); of = c[rec]
    for g in np.unique(c):
        for h in (0, 1):
            j = np.flatnonzero((of == g) & (half == h)); t = quick(np.asarray(X[j]), y[j]); o = np.flatnonzero(half != h)
            p = np.clip(np.concatenate([t.predict_proba(np.asarray(X[o[a:a + 200_000]]))[:, 1] for a in range(0, len(o), 200_000)]), 1e-6, 1 - 1e-6)
            loss = -np.where(y[o] == 1, np.log(p), np.log(1 - p)); f = rec[o]; s = np.bincount(f, loss, files); n = np.bincount(f, minlength=files); L[n > 0, g] = (s / np.maximum(n, 1))[n > 0]
    return L


if __name__ == "__main__":
    d, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); M = load(d, "meta"); rec = np.load(d + "/rec.npy"); y = np.load(d + "/y.npy"); X = np.load(d + "/X.npy", mmap_mode="r")
    fold = np.array([m["fold"] for m in M]); half = fold[rec]; files = len(M); kind = np.array([m["kind"].split(":")[0] for m in M])
    scale, axes, _ = load(d, "sorter"); at = np.r_[0, np.cumsum(np.bincount(rec))]; Z = axes.transform(scale.transform(np.array([picture(np.asarray(X[a:b])) for a, b in zip(at, at[1:])])))
    c = GaussianMixture(START, covariance_type="diag", n_init=3, random_state=0).fit(Z).predict(Z); print("start", np.bincount(c), flush=True)
    for r in range(ROUNDS):
        L = losses(X, y, rec, half, c, files); new = L.argmin(1)
        while True:
            n = np.bincount(new, minlength=L.shape[1]); small = [g for g in range(L.shape[1]) if 0 < n[g] < SMALL]
            if not small: break
            L[:, small[0]] = np.inf; new = L.argmin(1)
        moved = (new != c).mean(); print("round", r, "sizes", np.bincount(new, minlength=L.shape[1]), "moved %.3f" % moved, "loss: own group %.4f, best %.4f" % (L[np.arange(files), c].mean(), L.min(1).mean()), flush=True); c = new
        if moved < MOVED: break
    own = [int(g) for g in np.unique(c)]; keep(out, "cluster", (c, own)); keep(out, "loss", L)
    for g in own:
        u, n = np.unique(kind[c == g], return_counts=True); o = np.argsort(-n)[:8]; print("group", g, (c == g).sum(), "files", dict(zip(u[o], n[o])), "players %.1f" % np.mean([np.exp(m["shape"][0]) for m, x in zip(M, c) if x == g]), flush=True)
    sort = lambda w: HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20, random_state=0).fit(Z[w], c[w])
    right = np.concatenate([sort(fold != h).predict(Z[fold == h]) == c[fold == h] for h in (0, 1)]).mean(); print("detector right on the half it did not see: %.3f" % right, flush=True)
    keep(out, "sorter", (scale, axes, sort(np.ones(files, bool)))); rows = {f"C{g}": np.flatnonzero(c[rec] == g) for g in own}; keep(out, "rows", rows)
    for name, w in rows.items():
        for h in (0, 1): j = w[half[w] == h]; keep(out, f"first_{name}_{h}", trees(np.asarray(X[j]), y[j])); print(name, h, len(j), flush=True)
