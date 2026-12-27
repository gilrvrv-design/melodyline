import sys, pickle, numpy as np
from fit import load, table
tr, va = load(); del tr
M = pickle.load(open(sys.argv[2], "rb"))
lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
P = {n: M["sung"].predict_proba(F)[:, 1] for n, F, *_ in va}
names = iter([]) 
for a in (1.0, 0.75, 0.6, 0.5):
    it = iter([n for n, *_ in va])
    table(va, lambda F: 1 / (1 + np.exp(-(a * lg(P[next(it)]) + (1 - a) * lg(F[:, 483])))), lambda y: y == 2, f"new x {a:.2f}:")
