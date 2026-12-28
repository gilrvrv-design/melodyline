"""The gate: how far to trust the new trees in a piece. Learns it from the training pieces, then shows each weight A on
the pieces held back. Usage: gate.py <x2 folder> <x3 folder> <second trees.pkl> <gate out.pkl>"""
import sys, os, glob, pickle, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "round2"))
ARGS = sys.argv; sys.argv = [ARGS[0], ARGS[1]]
import numpy as np
from fit import load, line_f1, tidy, HGB
OLD, HALF, N_PIECE = 495, 496, 12

def summed(F):
    """What the gate reads of a piece: its twelve numbers and six summing up the two sets of chances."""
    old, new = F[:, OLD], F[:, HALF]
    return np.r_[F[0, :N_PIECE], old.mean(), old.std(), new.mean(), new.std(), np.abs(old - new).mean(), (np.abs(old - .5) > .4).mean()]

def loss(p, y):
    p = np.clip(p, 1e-4, 1 - 1e-4); return -(y * np.log(p) + (1 - y) * np.log(1 - p)).mean()

lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))

if __name__ == "__main__":
    tr, va = load()
    for f in sorted(glob.glob(ARGS[2] + "/*.npz")):
        z = np.load(f); va.append((os.path.basename(f)[:-4], tidy(z["F"]), z["y"], z["alone"], z["stream"], tuple(int(v) for v in z["sig"])))
    kind = np.array([t[0].split("_")[0] for t in tr]); kinds = collections.Counter(kind)
    G = np.array([summed(t[1]) for t in tr]); better = np.array([loss(t[1][:, HALF], t[2] == 2) < loss(t[1][:, OLD], t[2] == 2) for t in tr])
    w = np.array([1.0 / kinds[k] for k in kind])
    print("new fits better in:", " ".join(f"{k} {better[kind == k].mean():.2f} ({kinds[k]})" for k in sorted(kinds)), flush=True)
    make = lambda: HGB(max_iter=100, max_depth=3, min_samples_leaf=10, learning_rate=0.06, early_stopping=False, random_state=0)
    fold = np.array([sum(t[0].encode()) % 5 for t in tr]); out = np.zeros(len(tr))
    for k in range(5): out[fold == k] = make().fit(G[fold != k], better[fold != k], sample_weight=w[fold != k]).predict_proba(G[fold == k])[:, 1]
    print("gate, pieces it did not learn from, mean chance:", " ".join(f"{k} {out[kind == k].mean():.2f}" for k in sorted(kinds)), flush=True)
    gate = make().fit(G, better, sample_weight=w); pickle.dump(gate, open(ARGS[4], "wb"))
    M = pickle.load(open(ARGS[3], "rb"))
    P = [M["sung"].predict_proba(t[1])[:, 1] for t in va]; g = gate.predict_proba(np.array([summed(t[1]) for t in va]))[:, 1]
    vk = np.array([t[0].split("_")[0] for t in va])
    print("gate on the pieces held back:", " ".join(f"{k} {g[vk == k].mean():.2f} ({(vk == k).sum()})" for k in sorted(set(vk))), flush=True)
    def table(label, weight):
        by = collections.defaultdict(list)
        for (name, F, y, alone, stream, sig), p, gi in zip(va, P, g):
            a = weight(gi); c = 1 / (1 + np.exp(-(a * lg(p) + (1 - a) * lg(F[:, OLD]))))
            tp, n, t = line_f1(stream, sig, c, y == 2); by[name.split("_")[0]].append(2 * tp / max(n + t, 1))
        m = {k: 100 * np.mean(v) for k, v in sorted(by.items())}
        print(f"{label:14}", " ".join(f"{k} {v:.2f}" for k, v in m.items()), "| mean %.2f" % np.mean(list(m.values())), flush=True)
        return by
    res = {"1.3.0": table("1.3.0", lambda g: 0.0)}
    for a in (0.5, 0.6, 0.75, 1.0): res[f"fixed {a}"] = table(f"fixed {a}", lambda g, a=a: a)
    for a in (0.6, 0.75, 1.0): res[f"gate {a}"] = table(f"A {a} x gate", lambda g, a=a: a * g)
    pickle.dump(res, open(ARGS[4] + ".scores", "wb"))
