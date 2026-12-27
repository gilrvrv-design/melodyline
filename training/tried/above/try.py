"""The ideas on development music: try.py practice <half 0|1> | above <pieces.pkl>  -> a table by kind"""
import sys, pickle, zlib, collections, numpy as np
sys.path.insert(0, "/tmp/claude-0/s/910613016544/scratchpad/fix")
import lib
from multiprocessing import Pool
import line
V = {"1.3.0": None, "line 0.25": 0.25, "line 0.5": 0.5, "line 1": 1.0, "line 2": 2.0}; M = None
def score(N, y, got, rule):
    if rule == "practice":
        K = lambda i: {(round(N[k, 0] * 8), int(N[k, 2]) % 12) for k in i if y[k] >= 0}; A = K(np.where(y == 1)[0]); return 2 * len(A & K(got)) / max(1, len(A) + len(K(got)))
    key = [(N[i, 0], int(N[i, 2]) % 12) for i in np.where(y == 1)[0]]; hit = set(); ex = 0
    for i in got:
        h = [j for j, (a, p) in enumerate(key) if abs(a - N[i, 0]) < .13 and p == int(N[i, 2]) % 12]
        if h: hit.update(h)
        elif y[i] == 0: ex += 1
    return 2 * len(hit) / (len(key) + len(hit) + ex)
def one(a):
    name, kind, N, y, b, rule = a; N = N.astype(float); y = np.asarray(y).astype(int); u, p = np.unique(N[:, 4], return_inverse=True); ix = [np.where(p == k)[0] for k in range(len(u))]
    players = [[(N[j, 0], N[j, 1], int(N[j, 2]), int(N[j, 3])) for j in q] for q in ix]; cache = {}; out = {}
    global M
    if M is None: M = pickle.load(open("/tmp/claude-0/s/910613016544/scratchpad/fix/line_tog.pkl", "rb"))
    n = N.copy(); n[:, 0] -= min(n[:, 0].min(), 0); bar = b or 4.; P = np.clip(line.chance(M, n, p, len(u), bar), 1e-3, 1 - 1e-3); pb = np.maximum((n[:, 0] / bar + 1e-6).astype(int), 0); E = np.log(P / (1 - P))[p, pb]
    for v, w in V.items():
        ex = None if w is None else (lambda notes, w=w: w * E[np.array([ix[a][i] for a, i in notes.source])])
        out[v] = score(N, y, [ix[a][i] for a, i in lib.picks(players, (int(round(b)), 4), cache=cache, extra=ex)], rule)
    return name, kind, len(u), out, len(cache.get("out", ()))
if __name__ == "__main__":
    if sys.argv[1] == "practice":
        D = pickle.load(open("/tmp/claude-0/s/910613016544/scratchpad/part/exam.pkl", "rb")); h = int(sys.argv[2])
        J = [(str(d[1]), d[2].split(":")[0], d[3], d[4], d[5], "practice") for d in D if len(np.unique(d[3][:, 4])) >= 3 and zlib.crc32(str(d[1]).encode()) % 2 == h]
    else:
        J = [(o["file"], o["group"], o["T"], o["y"], o["bar"], "exam") for o in pickle.load(open(sys.argv[2], "rb"))["kept"]]
    with Pool(3) as pool: R = pool.map(one, J, chunksize=1)
    pickle.dump(R, open(sys.argv[3] if sys.argv[1] == "practice" else sys.argv[3], "wb")); G = collections.defaultdict(list)
    for r in R: G[r[1]].append(r)
    print(f"{'':14}   n  " + "  ".join(f"{v:>8}" for v in V) + "   pieces with a player left out")
    for k in sorted(G): print(f"{k:14}{len(G[k]):4}  " + "  ".join(f"{100*np.mean([r[3][v] for r in G[k]]):8.1f}" for v in V) + f"   {sum(r[4] > 0 for r in G[k])}")
