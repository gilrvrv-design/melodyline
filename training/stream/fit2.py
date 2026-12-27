import sys, pickle, numpy as np, collections
from fit import load, HGB, table
tr, va = load()
kinds = collections.Counter(n.split("_")[0] for n, *_ in tr)
F = np.vstack([t[1] for t in tr]); y = np.concatenate([t[2] for t in tr])
w = np.concatenate([np.full(len(t[2]), 400.0 / kinds[t[0].split("_")[0]] * (2 if t[0].startswith("pop") else 1)) for t in tr])
print(F.shape, flush=True)
table(va, lambda F: F[:, 483], lambda y: y == 2, "as it is, sung:")
table(va, lambda F: F[:, 484], lambda y: y == 2, "stage 1,  sung:")
table(va, lambda F: F[:, 485], lambda y: y >= 1, "stage 1,  both:")
out = {}
for key, target in (("sung", y == 2), ("both", y >= 1)):
    out[key] = HGB(max_iter=300, max_leaf_nodes=31, learning_rate=0.06, l2_regularization=1.0, min_samples_leaf=40,
                   early_stopping=False, random_state=0).fit(F, target, sample_weight=w)
pickle.dump(out, open(sys.argv[2], "wb"))
table(va, lambda F: out["sung"].predict_proba(F)[:, 1], lambda y: y == 2, "stage 2,  sung:")
table(va, lambda F: out["both"].predict_proba(F)[:, 1], lambda y: y >= 1, "stage 2,  both:")
