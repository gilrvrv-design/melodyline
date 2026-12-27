"""Learns the one-stream trees from prep.py's examples and scores them on its validation
pieces. Usage: fit.py <x folder> <out.pkl>"""
import sys, glob, os, pickle, collections
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from melodyline.notes import Notes
from melodyline.path import best_line

X = sys.argv[1]
def tidy(F):
    """No blanks: the trees are given a number everywhere."""
    return np.nan_to_num(F, nan=-99.0, posinf=1e6, neginf=-1e6)

def load():
    tr, va = [], []
    for f in sorted(glob.glob(X + "/*.npz")):
        z = np.load(f); name = os.path.basename(f)[:-4]
        (va if len(z["stream"]) else tr).append((name, tidy(z["F"]), z["y"], z["alone"], z["stream"], tuple(int(v) for v in z["sig"])))
    return tr, va

def line_f1(stream, sig, chance, truth):
    notes = Notes.of([[tuple(r) for r in stream.tolist()]], sig)
    back = np.array([i for _, i in notes.source]); c = chance[back]
    took = np.zeros(len(stream), bool)
    took[back[sorted({*best_line(notes, c), *np.flatnonzero(notes.alone).tolist()})]] = True
    tp = (took & truth).sum(); return tp, took.sum(), truth.sum()

def table(va, chance_of, truth_of, label):
    by = collections.defaultdict(list)
    for name, F, y, alone, stream, sig in va:
        tp, p, t = line_f1(stream, sig, chance_of(F), truth_of(y))
        by[name.split("_")[0]].append(2 * tp / max(p + t, 1))
    print(label, " ".join(f"{k} {np.mean(v):.4f} ({len(v)})" for k, v in sorted(by.items())), flush=True)

if __name__ == "__main__":
    tr, va = load()
    kinds = collections.Counter(n.split("_")[0] for n, *_ in tr)
    print("train pieces", dict(kinds), "val", dict(collections.Counter(n.split("_")[0] for n, *_ in va)), flush=True)
    F = np.vstack([t[1] for t in tr]); y = np.concatenate([t[2] for t in tr])
    w = np.concatenate([np.full(len(t[2]), 400.0 / kinds[t[0].split("_")[0]]) for t in tr])   # each kind counts alike... pop a little more
    w[np.concatenate([np.full(len(t[2]), t[0].startswith("pop")) for t in tr])] *= 2
    print("rows", F.shape, "sung %.3f lead %.3f" % ((y == 2).mean(), (y == 1).mean()), flush=True)
    table(va, lambda F: F[:, -1], lambda y: y == 2, "as it is,  sung:")
    table(va, lambda F: F[:, -1], lambda y: y >= 1, "as it is,  both:")
    models = {}
    for key, target in (("sung", y == 2), ("both", y >= 1)):
        m = HGB(max_iter=400, max_leaf_nodes=31, learning_rate=0.06, l2_regularization=1.0, min_samples_leaf=40,
                early_stopping=False, random_state=0).fit(F, target, sample_weight=w)
        models[key] = m
    pickle.dump(models, open(sys.argv[2], "wb"))
    table(va, lambda F: models["sung"].predict_proba(F)[:, 1], lambda y: y == 2, "new trees, sung:")
    table(va, lambda F: models["both"].predict_proba(F)[:, 1], lambda y: y >= 1, "new trees, both:")
