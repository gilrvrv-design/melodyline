"""The clusters again without the clues that depend on loudness: quiet.py <pool folder> <folder of d*.pkl> <one-part folder> <several-parts folder>
Only the clustering and where the test files fall; no model is taught."""
import glob, os, pickle, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit import picture
from shape import notes_of
from melodyline.clues import note_clues
from sklearn.decomposition import PCA
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

if __name__ == "__main__":
    d = sys.argv[1]; M = pickle.load(open(d + "/meta.pkl", "rb")); rec = np.load(d + "/rec.npy"); X = np.load(d + "/X.npy", mmap_mode="r")
    loud = np.zeros(412, bool)  # a clue depends on loudness if it changes when every note is given the same loudness
    for _, _, N, _, bar, _ in pickle.load(open(sys.argv[2] + "/d6.pkl", "rb"))[:12]:
        N = np.asarray(N, float); a = note_clues(notes_of(N, bar)[0]); N[:, 3] = 64; b = note_clues(notes_of(N, bar)[0])
        loud |= (~np.isclose(np.nan_to_num(a, nan=-99.0), np.nan_to_num(b, nan=-99.0))).any(0)
    keep = np.tile(~loud, 3); print("clues that depend on loudness:", loud.sum(), "of 412", flush=True)
    at = np.r_[0, np.cumsum(np.bincount(rec))]; S = np.array([picture(np.asarray(X[a:b])) for a, b in zip(at, at[1:])])[:, keep]
    scale = StandardScaler().fit(S); axes = PCA(0.9, random_state=0).fit(scale.transform(S)); Z = axes.transform(scale.transform(S))
    fits = {k: GaussianMixture(k, covariance_type="diag", n_init=3, random_state=0).fit(Z) for k in range(2, 13)}; bic = {k: m.bic(Z) for k, m in fits.items()}
    K = min(bic, key=bic.get); mix = fits[K]; c = mix.predict(Z); print("axes", Z.shape[1], "clusters", K, flush=True)
    kind = np.array([m["kind"].split(":")[0] for m in M])
    for k in range(K):
        u, n = np.unique(kind[c == k], return_counts=True); o = np.argsort(-n)[:6]; print("cluster", k, (c == k).sum(), dict(zip(u[o], n[o])), "players %.1f" % np.mean([np.exp(m["shape"][0]) for m, x in zip(M, c) if x == k]))
    print("POP909 in one part falls in:", dict(zip(*np.unique(c[kind == "pop1"], return_counts=True))))
    T = {}
    for path in sorted(glob.glob(sys.argv[3] + "/*.npz")) + sorted(glob.glob(sys.argv[4] + "/*.npz")):
        z = np.load(path); k = int(mix.predict(axes.transform(scale.transform([picture(np.nan_to_num(z["clues"], nan=-99.0))[keep]])))[0]); T.setdefault(str(z["kind"]), []).append(k)
    for g, v in T.items(): print("test", g, len(v), dict(zip(*np.unique(v, return_counts=True))))
    pickle.dump((loud, scale, axes, mix, c), open(d + "/quiet.pkl", "wb"))
