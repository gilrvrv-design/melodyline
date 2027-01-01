"""The clusters and their models: fit.py first|around|second|test <pool folder> [<folder of d*.pkl> <pop learning folder> | <one-part folder> <several-parts folder> out.json]
first: the clusters, and each model's first trees on either half of the songs.   around: every drawn note's chances around, from the half that did not see its song.
second: each model's first trees on all its notes and its second trees.          test: the test songs."""
import glob, json, os, pickle, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import notes_of
from melodyline.context import chances_around

SMALL, MOST = 300, 1_200_000
def trees(X, y):
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=1.0, early_stopping=False, random_state=0).fit(X, y)
load = lambda d, name: pickle.load(open(f"{d}/{name}.pkl", "rb")); keep = lambda d, name, x: pickle.dump(x, open(f"{d}/{name}.pkl", "wb"))


def picture(clues):
    """A file as the model sees it, nothing picked by hand: of each of the 412 clues over the file's notes, the mean, the spread and the share missing."""
    there = clues != -99.0; n = np.maximum(there.sum(0), 1); mean = np.where(there, clues, 0).sum(0) / n
    return np.r_[mean, np.sqrt(np.where(there, (clues - mean) ** 2, 0).sum(0) / n), 1 - there.mean(0)]


def nearest(sorter, pictures):
    scale, axes, mix = sorter; return mix.predict(axes.transform(scale.transform(np.asarray(pictures, float))))


if __name__ == "__main__":
    stage, d = sys.argv[1], sys.argv[2]; M = load(d, "meta"); rec = np.load(d + "/rec.npy"); y = np.load(d + "/y.npy")
    if stage == "first":
        from sklearn.decomposition import PCA
        from sklearn.mixture import GaussianMixture
        from sklearn.preprocessing import StandardScaler
        X = np.load(d + "/X.npy", mmap_mode="r"); at = np.r_[0, np.cumsum(np.bincount(rec))]; S = np.array([picture(np.asarray(X[a:b])) for a, b in zip(at, at[1:])])
        scale = StandardScaler().fit(S); axes = PCA(0.9, random_state=0).fit(scale.transform(S)); Z = axes.transform(scale.transform(S))
        fits = {k: GaussianMixture(k, covariance_type="diag", n_init=3, random_state=0).fit(Z) for k in range(2, 13)}; bic = {k: m.bic(Z) for k, m in fits.items()}
        K = min(bic, key=bic.get); mix = fits[K]; c = mix.predict(Z); print("axes", Z.shape[1], "BIC", {k: round(v) for k, v in bic.items()}, "clusters", K, flush=True)
        own = [k for k in range(K) if (c == k).sum() >= SMALL]; keep(d, "sorter", (scale, axes, mix)); keep(d, "cluster", (c, own))
        for k in range(K):
            kinds = {}
            for m, x in zip(M, c):
                if x == k: kinds[m["kind"].split(":")[0]] = kinds.get(m["kind"].split(":")[0], 0) + 1
            shapes = np.array([m["shape"] for m, x in zip(M, c) if x == k])
            print("cluster", k, (c == k).sum(), "files", "" if k in own else "(no model)", dict(sorted(kinds.items(), key=lambda t: -t[1])[:6]), "players %.1f, notes a beat %.1f" % (np.exp(shapes[:, 0]).mean(), shapes[:, 2].mean()), flush=True)
        half = np.array([m["fold"] for m in M])[rec]; r = np.random.default_rng(0)
        X = np.load(d + "/X.npy", mmap_mode="r"); half = np.array([m["fold"] for m in M])[rec]; r = np.random.default_rng(0)
        G = np.sort(r.permutation(len(y))[:MOST]); rows = {"G": G, **{f"C{k}": np.flatnonzero(c[rec] == k) for k in own}}; keep(d, "rows", rows)
        for name, w in rows.items():
            for h in (0, 1): j = w[half[w] == h]; keep(d, f"first_{name}_{h}", trees(np.asarray(X[j]), y[j])); print(name, h, len(j), flush=True)
    if stage == "around":
        c, own = load(d, "cluster"); first = {(n, h): load(d, f"first_{n}_{h}") for n in ["G"] + [f"C{k}" for k in own] for h in (0, 1) if os.path.exists(f"{d}/first_{n}_{h}.pkl")}  # a model taught before is left as it is
        at = np.r_[0, np.cumsum([len(m["rows"]) for m in M])]; out = {"G": None, "C": None}; source = None
        for i, m in enumerate(M):
            if m["source"] != source and m["source"] != "pop": source = m["source"]; D = pickle.load(open(f"{sys.argv[3]}/{source}", "rb")); print(source, i, flush=True)
            if m["source"] == "pop": z = np.load(f"{sys.argv[4]}/{m['at']}"); P = z["players"]; N, bar, clues = np.column_stack([P[:, 1:5], P[:, 0]]), 4.0, z["clues"]
            else: _, _, N, _, bar, clues = D[m["at"]]
            notes, o = notes_of(np.asarray(N, float), bar); clues = np.nan_to_num(np.asarray(clues, np.float32)[o], nan=-99.0); where = np.empty(len(o), int); where[o] = np.arange(len(o))
            for tag, name in (("G", "G"), ("C", f"C{c[i]}")):
                if (name, 0) not in first: continue
                a = chances_around(notes, first[name, 1 - m["fold"]].predict_proba(clues)[:, 1])[where[m["rows"]]]
                if out[tag] is None: out[tag] = np.full((at[-1], a.shape[1]), np.nan, np.float32)
                out[tag][at[i]:at[i + 1]] = a
        [np.save(d + f"/around_{tag}.npy", a) for tag, a in out.items() if a is not None]
    if stage == "second":
        c, own = load(d, "cluster"); rows = load(d, "rows"); X = np.load(d + "/X.npy", mmap_mode="r")
        for name, w in rows.items():
            A = np.load(d + f"/around_{'G' if name == 'G' else 'C'}.npy", mmap_mode="r")
            keep(d, f"model_{name}", (trees(np.asarray(X[w]), y[w]), trees(np.nan_to_num(np.asarray(A[w]), nan=-99.0), y[w]))); print(name, len(w), flush=True)
    if stage == "test":
        from melodyline.carrier import carried
        from melodyline.finder import _line
        from melodyline.notes import Notes
        c, own = load(d, "cluster"); sorter = load(d, "sorter"); model = {n: load(d, f"model_{n}") for n in ["G"] + [f"C{k}" for k in own]}; out = []
        for path in sorted(glob.glob(sys.argv[3] + "/*.npz")) + sorted(glob.glob(sys.argv[4] + "/*.npz")):
            z = np.load(path); P = z["players"]; n = Notes.of([[(s, du, int(p), int(v)) for i, s, du, p, v in P if i == q] for q in range(int(P[:, 0].max()) + 1)], tuple(int(x) for x in z["sig"]))
            src = {x: i for i, x in enumerate(n.source)}; t = z["truth"]; clues = np.nan_to_num(z["clues"], nan=-99.0); k = int(nearest(sorter, [picture(clues)])[0])
            def f1(chance):
                got = np.zeros(len(t), bool); got[[src[x] for x in _line(n, carried(n, chance, z["clues"]))]] = True; got &= t >= 0; return 2 * (got & (t == 1)).sum() / max(1, got.sum() + (t == 1).sum())
            def by(name): a, b = model[name]; return f1(b.predict_proba(np.nan_to_num(chances_around(n, a.predict_proba(clues)[:, 1]), nan=-99.0))[:, 1])
            g = by("G"); out.append(dict(file=os.path.basename(path)[:-4], kind=str(z["kind"]), work=str(z["work"]), cluster=k, **{"1.3.0": f1(z["chance"]), "G": g, "clusters": by(f"C{k}") if k in own else g}))
            json.dump(out, open(sys.argv[5], "w"), default=float)
