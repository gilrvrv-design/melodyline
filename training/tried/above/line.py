"""How much a part's line sounds like a melody, bar by bar, from the line alone: its steps, leaps, repeats and rhythm,
and whether its phrases are played again, by itself or by another part. Never its height.
line.py train.pkl model.pkl  trains the trees."""
import sys, pickle, zlib, collections, numpy as np
NAMES = ["onsets a bar", "length", "length spread", "sounding", "same", "step", "third", "leap", "wide", "mean step", "turns", "on the beat", "pitch spread",
         "notes an onset", "longest", "pitch classes", "own phrases again", "others' phrases", "phrases", "bars playing"]
def lines(N, p, n):
    """Each part's top line: (onset, length, pitch, notes at that onset)."""
    out = []
    for k in range(n):
        q = N[p == k]; g = np.round(q[:, 0] * 12).astype(int); o = np.lexsort((-q[:, 2], g)); q, g = q[o], g[o]; first = np.r_[True, g[1:] != g[:-1]]
        out.append(np.column_stack([q[first, 0], q[first, 1], q[first, 2], np.diff(np.r_[np.flatnonzero(first), len(q)])]))
    return out
def feats(N, p, n, bar, width=2):
    """F[part, bar, clue] and its difference from the mean of the parts playing around that bar; playing[part, bar]."""
    L = lines(N, p, n); B = int(max((l[:, 0].max() if len(l) else 0) for l in L) / bar + 1e-6) + 1; F = np.full((n, B, len(NAMES)), np.nan)
    grams = []
    for l in L:
        iv = np.diff(l[:, 2]).astype(int); g = [tuple(iv[i:i + 4]) if len(set(iv[i:i + 4])) > 1 else None for i in range(max(len(iv) - 3, 0))]; grams.append(g)
    count = [collections.Counter(x for x in g if x) for g in grams]; allc = collections.Counter(x for c in count for x in c.elements())
    for k, l in enumerate(L):
        if len(l) < 2: continue
        b = np.maximum((l[:, 0] / bar + 1e-6).astype(int), 0); iv = np.diff(l[:, 2]); a = np.abs(iv); g = grams[k]
        own = np.array([count[k][x] > 1 if x else False for x in g] + [False] * (len(l) - len(g))); oth = np.array([allc[x] > count[k][x] if x else False for x in g] + [False] * (len(l) - len(g)))
        has = np.array([x is not None for x in g] + [False] * (len(l) - len(g)))
        for x in np.unique(b):
            i0, i1 = np.searchsorted(b, x - width), np.searchsorted(b, x + width, side="right"); w = l[i0:i1]
            if len(w) < 3: continue
            ai = a[i0:i1 - 1]; v = iv[i0:i1 - 1]; span = (min(x + width, B - 1) - max(x - width, 0) + 1); d = np.minimum(w[:, 1], 2 * bar); nz = v[v != 0]
            F[k, x] = [len(w) / span, d.mean(), d.std() / max(d.mean(), 1e-6), min(d.sum() / (span * bar), 2), (ai == 0).mean(), ((ai > 0) & (ai <= 2)).mean(), ((ai > 2) & (ai <= 4)).mean(),
                       ((ai > 4) & (ai <= 7)).mean(), (ai > 7).mean(), ai.mean(), (np.diff(np.sign(nz)) != 0).mean() if len(nz) > 1 else 0, (np.abs(w[:, 0] - np.round(w[:, 0])) < .05).mean(), w[:, 2].std(),
                       w[:, 3].mean(), d.max() / max(d.mean(), 1e-6), len(set(w[:, 2].astype(int) % 12)) / 7, own[i0:i1].mean(), oth[i0:i1].mean(), has[i0:i1].mean(), len(np.unique(b[i0:i1])) / span]
    playing = ~np.isnan(F[:, :, 0])
    with np.errstate(all="ignore"):
        import warnings; warnings.simplefilter("ignore"); rel = F - np.nanmean(F, 0, keepdims=True)
    return np.concatenate([F, rel, np.broadcast_to(playing.sum(0)[None, :, None], (n, B, 1))], 2), playing
def chance(model, N, p, n, bar):
    """Each (part, bar)'s chance of carrying the melody; 0.5 where the part does not play enough to say."""
    X, playing = feats(N, p, n, bar); P = np.full(playing.shape, .5)
    if playing.any(): P[playing] = model.predict_proba(X[playing])[:, 1]
    return P
def rows(k, d):
    f, sid, kind, N, y, bar = d; N = N.astype(float); u, p = np.unique(N[:, 4], return_inverse=True)
    if not (y == 1).any() or N[:, 0].max() > 4000: return None
    N[:, 0] -= min(N[:, 0].min(), 0); bar = bar or 4.; X, playing = feats(N, p, len(u), bar); b = np.maximum((N[:, 0] / bar + 1e-6).astype(int), 0)
    Y = np.zeros(playing.shape); np.add.at(Y, (p[y == 1], b[y == 1]), 1); r = np.random.default_rng(zlib.crc32(f"{f}{k}".encode()))
    bs = np.where((Y.sum(0) > 0) & (playing.sum(0) > 1))[0]
    if not len(bs): return None
    bs = np.sort(r.choice(bs, min(len(bs), 8), replace=False))
    return zlib.crc32(str(sid).encode()) % 10 == 0, np.concatenate([X[playing[:, x], x] for x in bs]).astype("f4"), np.concatenate([(Y[:, x] == Y[:, x].max())[playing[:, x]] for x in bs]), kind.split(":")[0]
if __name__ == "__main__":
    from sklearn.ensemble import HistGradientBoostingClassifier as H
    from multiprocessing import Pool
    D = pickle.load(open(sys.argv[1], "rb"))
    with Pool(3) as pool: R = [r for r in pool.starmap(rows, enumerate(D), chunksize=50) if r]
    L = [r for r in R if not r[0]]; V = [r for r in R if r[0]]; X = np.concatenate([r[1] for r in L]); y = np.concatenate([r[2] for r in L])
    m = H(max_iter=300, random_state=0, early_stopping=False).fit(X, y); pickle.dump(m, open(sys.argv[2], "wb"))
    from sklearn.metrics import roc_auc_score
    print("versions", len(R), "rows", X.shape, "held-back AUC %.3f" % roc_auc_score(np.concatenate([r[2] for r in V]), m.predict_proba(np.concatenate([r[1] for r in V]))[:, 1]))
    for k in sorted({r[3] for r in V}):
        v = [r for r in V if r[3] == k]; yy = np.concatenate([r[2] for r in v]); print(f"  {k:6} AUC %.3f" % roc_auc_score(yy, m.predict_proba(np.concatenate([r[1] for r in v]))[:, 1]) if 0 < yy.mean() < 1 else k)
