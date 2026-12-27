"""melodyline with the part picker's chance in the carrier step, for several weights:
try.py <melodyline src> <model.pkl> <records.pkl> <out.pkl> [half: 0 choosing, 1 checking, 2 all]"""
import sys, pickle, zlib, numpy as np
sys.path.insert(0, sys.argv[1])
import partsys as ps
import melodyline.finder as F, melodyline.carrier as C
from melodyline.notes import Notes
from melodyline.path import best_line
from multiprocessing import Pool
WS = (0, 0.25, 0.5, 1, 1.5, 2, 3); M = None
def carried(notes, chance, clues, extra, w):
    """carrier.carried, the player of each bar picked with ``extra`` (log odds a note) times ``w`` added."""
    chance = np.clip(chance, 1e-3, 1 - 1e-3); evidence = np.log(chance / (1 - chance)); bar = notes.bar_of(notes.bar)
    leaders = C._carriers(C._by_bar(evidence + w * extra, bar, notes.player, notes.players)); carrier = leaders[bar]
    plays = np.zeros((bar.max() + 1, notes.players), bool); plays[bar, notes.player] = True
    evidence = evidence + np.where(notes.player == carrier, C.LIFT, -C.LIFT * plays[bar, carrier]); result = 1 / (1 + np.exp(-evidence))
    if notes.players >= C.MIN_PLAYERS and C.needs_orchestra(notes, chance) and not C.vocal_lead(notes, leaders[np.unique(bar)]): return C.blend(notes, clues, result)
    return result
def one(d):
    global M
    if M is None: M = pickle.load(open(sys.argv[2], "rb"))
    f, sid, kind, N, y, b = d; N = N.astype(float); y = y.astype(int); u, p = np.unique(N[:, 4], return_inverse=True); ix = [np.where(p == k)[0] for k in range(len(u))]
    sig = (int(round(b)), 4); players = [[(N[j, 0], N[j, 1], int(N[j, 2]), int(N[j, 3])) for j in q] for q in ix]
    notes = Notes.of(players, sig); row = np.array([ix[a][i] for a, i in notes.source])
    n = N.copy(); n[:, 0] -= min(n[:, 0].min(), 0); bar = b or 4.; W, w, c = ps.feats(n[:, :4], p, len(u), bar); P = np.clip(ps.chance(M["bar"], w), 1e-3, 1 - 1e-3)
    pb = np.maximum((n[:, 0] / bar + 1e-6).astype(int), 0); extra = np.log(P / (1 - P))[p, pb][row]
    first, second = F._trees(); clues = F.note_clues(notes); clean = np.nan_to_num(clues, nan=F.MISSING)
    chance = second.chance(F.chances_around(notes, first.chance(clean))); alone = np.flatnonzero(notes.alone).tolist()
    K = lambda i: {(round(N[k, 0] * 8), int(N[k, 2]) % 12) for k in i if y[k] >= 0}; A = K(np.where(y == 1)[0]); f1 = lambda got: 2 * len(A & K(got)) / max(1, len(A) + len(K(got)))
    out = [f1(row[sorted({*best_line(notes, carried(notes, chance, clues, extra, x)), *alone})]) for x in WS]
    ref = [ix[a][i] for a, i in F.find_melody(players, sig)]; q = ps.path(P, c, 2.0); z = np.where(p == q[pb])[0]
    return f, sid, kind, len(u), out, f1(ref), f1(z)
if __name__ == "__main__":
    D = pickle.load(open(sys.argv[3], "rb")); half = int(sys.argv[5])
    D = [d for d in D if len(np.unique(d[3][:, 4])) >= 3 and (half == 2 or zlib.crc32(str(d[1]).encode()) % 2 == half)]
    with Pool(3) as pool: R = pool.map(one, D, chunksize=2)
    pickle.dump(R, open(sys.argv[4], "wb"))
    import collections; G = collections.defaultdict(list)
    for r in R: G[r[2].split(":")[0]].append(r)
    print("kind      n   1.3.0 | " + " ".join(f"W={x:<4}" for x in WS) + " | picker")
    for k in sorted(G):
        v = G[k]; print(f"{k:8}{len(v):4}  {100*np.mean([r[5] for r in v]):5.1f} | " + " ".join(f"{100*np.mean([r[4][i] for r in v]):6.1f}" for i in range(len(WS))) + f" | {100*np.mean([r[6] for r in v]):5.1f}")
