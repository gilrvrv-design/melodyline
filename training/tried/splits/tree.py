"""A tree of splits on a file's picture, each kept only if confirmed: tree.py <pool folder of the clusters trial> <out folder>
Writes, for the clusters trial's fit.py (around, second, test): cluster.pkl, rows.pkl, sorter.pkl and each leaf's first trees on either half."""
import hashlib, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "clusters"))
from fit import keep, load, picture, trees
from sklearn.ensemble import HistGradientBoostingClassifier

AXES, LEVELS, FEWEST, MOST = 6, 3, 1500, 300_000


class Tree:
    """The kept splits: a file's leaf from its picture on the principal axes."""
    def __init__(self, splits): self.splits = splits  # node -> (axis, cut); a node's sides are 2 * node + 1 and 2 * node + 2
    def predict(self, Z):
        at = np.zeros(len(Z), int)
        for _ in range(LEVELS):
            for node, (axis, cut) in self.splits.items(): w = at == node; at[w] = 2 * node + 1 + (Z[w, axis] > cut)
        return at


def loss(t, X, y, rows): p = np.clip(np.concatenate([t.predict_proba(np.asarray(X[rows[a:a + 200_000]]))[:, 1] for a in range(0, len(rows), 200_000)]), 1e-6, 1 - 1e-6); return -np.where(y[rows] == 1, np.log(p), np.log(1 - p))


def scored(X, y, rec, part, inside, files, r):
    """Each file's mean loss under trees taught on these files: a learning file by the half that did not see it, a confirming file by both."""
    s = np.zeros(files); n = np.zeros(files)
    for h in (0, 1):
        j = np.flatnonzero(inside[rec] & (part[rec] == h)); j = np.sort(r.permutation(j)[:MOST])
        t = HistGradientBoostingClassifier(max_iter=100, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=1.0, early_stopping=False, random_state=0).fit(np.asarray(X[j]), y[j])
        o = np.flatnonzero(inside[rec] & (part[rec] != h)); l = loss(t, X, y, o); w = np.where(part[rec[o]] == 2, 0.5, 1.0); s += np.bincount(rec[o], l * w, files); n += np.bincount(rec[o], w, files)
    return s / np.maximum(n, 1)


if __name__ == "__main__":
    d, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); M = load(d, "meta"); rec = np.load(d + "/rec.npy"); y = np.load(d + "/y.npy"); X = np.load(d + "/X.npy", mmap_mode="r"); files = len(M)
    part = np.array([2 if hashlib.sha1(str(m["song"]).encode()).digest()[1] % 5 == 0 else m["fold"] for m in M]); kind = np.array([m["kind"].split(":")[0] for m in M]); r = np.random.default_rng(0)
    scale, axes, _ = load(d, "sorter"); at = np.r_[0, np.cumsum(np.bincount(rec))]; Z = axes.transform(scale.transform(np.array([picture(np.asarray(X[a:b])) for a, b in zip(at, at[1:])])))
    print("files", files, "confirming", (part == 2).sum(), flush=True); splits = {}; leaf = np.zeros(files, int); open_nodes = [0]
    while open_nodes:
        node = open_nodes.pop(0); inside = leaf == node
        if node >= 2 ** (LEVELS) - 1: continue
        whole = scored(X, y, rec, part, inside, files, r); learn = inside & (part != 2); confirm = inside & (part == 2); best = None
        for axis in range(AXES):
            cut = float(np.median(Z[inside, axis])); up = inside & (Z[:, axis] > cut); low = inside & ~up
            if min(up.sum(), low.sum()) < FEWEST: continue
            sides = np.where(up, scored(X, y, rec, part, up, files, r), scored(X, y, rec, part, low, files, r)); fall = float((whole - sides)[learn].mean())
            print("node", node, "axis", axis, "fall on the learning part %.4f" % fall, "(whole %.4f)" % whole[learn].mean(), flush=True)
            if best is None or fall > best[0]: best = (fall, axis, cut, sides)
        if best is None: continue
        fall, axis, cut, sides = best; g = (whole - sides)[confirm]; lo, hi = np.percentile(g[np.random.default_rng(0).integers(0, len(g), (10000, len(g)))].mean(1), [2.5, 97.5])
        print("node", node, "chosen axis", axis, "confirming files", len(g), "fall %.4f (%.4f to %.4f)" % (g.mean(), lo, hi), "KEPT" if lo > 0 else "not kept", flush=True)
        if lo > 0: splits[node] = (axis, cut); leaf[inside] = 2 * node + 1 + (Z[inside, axis] > cut); open_nodes += [2 * node + 1, 2 * node + 2]
    keep(out, "splits", splits)
    if not splits: print("no split kept: one general model"); sys.exit()
    own = [int(g) for g in np.unique(leaf)]; keep(out, "cluster", (leaf, own)); keep(out, "sorter", (scale, axes, Tree(splits)))
    for g in own:
        u, n = np.unique(kind[leaf == g], return_counts=True); o = np.argsort(-n)[:8]; print("leaf", g, (leaf == g).sum(), "files", dict(zip(u[o].tolist(), n[o].tolist())), "players %.1f" % np.mean([np.exp(m["shape"][0]) for m, x in zip(M, leaf) if x == g]), flush=True)
    fold = np.array([m["fold"] for m in M])[rec]; rows = {f"C{g}": np.flatnonzero(leaf[rec] == g) for g in own}; keep(out, "rows", rows)
    for name, w in rows.items():
        for h in (0, 1): j = w[fold[w] == h]; keep(out, f"first_{name}_{h}", trees(np.asarray(X[j]), y[j])); print(name, h, len(j), flush=True)
