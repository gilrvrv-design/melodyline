"""Stage 1 as two half models (each learns from one half of the pieces) and a whole one."""
import sys, pickle, numpy as np, collections
from fit import load, HGB
def half(name): return sum(name.encode()) % 2
if __name__ == "__main__":
    tr, va = load()
    kinds = collections.Counter(n.split("_")[0] for n, *_ in tr)
    F = np.vstack([t[1] for t in tr]); y = np.concatenate([t[2] for t in tr])
    w = np.concatenate([np.full(len(t[2]), 400.0 / kinds[t[0].split("_")[0]] * (2 if t[0].startswith("pop") else 1)) for t in tr])
    h = np.concatenate([np.full(len(t[2]), half(t[0])) for t in tr])
    out = {}
    for part, rows in (("a", h == 0), ("b", h == 1), ("all", h >= 0)):
        for key, target in (("sung", y == 2), ("both", y >= 1)):
            out[part, key] = HGB(max_iter=400, max_leaf_nodes=31, learning_rate=0.06, l2_regularization=1.0, min_samples_leaf=40,
                                 early_stopping=False, random_state=0).fit(F[rows], target[rows], sample_weight=w[rows])
            print(part, key, rows.sum(), flush=True)
    pickle.dump(out, open(sys.argv[2], "wb"))
