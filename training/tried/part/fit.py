"""partsys.py's training, from the light practice records: fit.py train.pkl model.pkl"""
import sys, pickle, zlib, numpy as np
import partsys as ps
from sklearn.ensemble import HistGradientBoostingClassifier as H
def row(k, d):
    f, sid, kind, N, y, bar = d; n = N.astype(float); u, p = np.unique(n[:, 4], return_inverse=True)
    if not (y == 1).any() or n[:, 0].max() > 4000: return None
    n[:, 0] -= min(n[:, 0].min(), 0); bar = bar or 4.; W, w, c = ps.feats(n[:, :4], p, len(u), bar); b = np.maximum((n[:, 0] / bar + 1e-6).astype(int), 0)
    Y = np.zeros(c.shape); np.add.at(Y, (p[y == 1], b[y == 1]), 1); r = np.random.default_rng(zlib.crc32(f"{f}{k}".encode()))
    bs = np.where(Y.sum(0) > 0)[0]; bs = np.sort(r.choice(bs, min(len(bs), 8), replace=False)); held = zlib.crc32(str(sid).encode()) % 10 == 0
    br = [(w[:, c[:, x] > 0, x].T, (Y[:, x] == Y[:, x].max())[c[:, x] > 0]) for x in bs]
    return held, np.concatenate([x for x, _ in br]).astype("f4"), np.concatenate([y for _, y in br])
D = pickle.load(open(sys.argv[1], "rb")); R = [r for k, d in enumerate(D) if (r := row(k, d))]
L = [r for r in R if not r[0]]; X = np.concatenate([r[1] for r in L]); y = np.concatenate([r[2] for r in L])
m = H(max_iter=300, random_state=0, early_stopping=False).fit(X, y); V = [r for r in R if r[0]]
print("versions", len(R), "held back", len(V), "rows", X.shape)
pickle.dump({"bar": m}, open(sys.argv[2], "wb"))
