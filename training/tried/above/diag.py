"""On the development scores: per bar, does each source name the part that holds the melody? line trees / 1.3.0's summed note evidence / highest part."""
import sys, pickle, collections, numpy as np
sys.path.insert(0, "/tmp/claude-0/s/910613016544/scratchpad/fix"); import lib, line
import melodyline.carrier as C
M = pickle.load(open("line.pkl", "rb")); K = pickle.load(open(sys.argv[1], "rb"))["kept"]; G = collections.defaultdict(lambda: np.zeros(4))
for o in K:
    N = o["T"].astype(float); y = np.asarray(o["y"]); u, p = np.unique(N[:, 4], return_inverse=True); n = len(u); bar = o["bar"] or 4.; b = np.maximum((N[:, 0] / bar + 1e-6).astype(int), 0); B = b.max() + 1
    Y = np.zeros((n, B)); np.add.at(Y, (p[y == 1], b[y == 1]), 1); P = line.chance(M, N, p, n, bar)[:, :B]
    ix = [np.where(p == k)[0] for k in range(n)]; players = [[(N[j, 0], N[j, 1], int(N[j, 2]), int(N[j, 3])) for j in q] for q in ix]
    notes, clues, clean, initial, context, ch = lib.chances(players, (int(round(bar)), 4), 0); src = np.array([ix[a][i] for a, i in notes.source]); ch = np.clip(ch, 1e-3, 1 - 1e-3)
    E = np.full((n, B), -np.inf); cnt = np.zeros((n, B)); s = np.zeros((n, B)); np.add.at(s, (p[src], b[src]), np.log(ch / (1 - ch))); np.add.at(cnt, (p[src], b[src]), 1); E[cnt > 0] = s[cnt > 0]
    H = np.full((n, B), -np.inf); hs = np.zeros((n, B)); np.add.at(hs, (p, b), N[:, 2]); c2 = np.zeros((n, B)); np.add.at(c2, (p, b), 1); H[c2 > 0] = hs[c2 > 0] / c2[c2 > 0]
    Pl = np.where(c2 > 0, P, -1)
    for x in np.where(Y.sum(0) > 0)[0]:
        t = Y[:, x] == Y[:, x].max(); G[o["group"]] += [t[Pl[:, x].argmax()], t[E[:, x].argmax()], t[H[:, x].argmax()], 1]
print(f"{'':14} bars   line  1.3.0 evidence  highest part")
for k, v in sorted(G.items()): print(f"{k:14}{int(v[3]):5}  {100*v[0]/v[3]:5.1f}  {100*v[1]/v[3]:5.1f}  {100*v[2]/v[3]:5.1f}")
