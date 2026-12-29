"""Each file told by its words, asked: its parts as the model sees them, and the melody found leaning towards a right
name, a hard wrong one and any wrong one. ask.py lakh.pkl parts.pkl out.pkl  (from $MELODYLINE_WORK/m101; rules: RULES.md)"""
import os, sys, pickle, zlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "round2"), os.path.join(HERE, "..", "..", "..", "sources")]
from multiprocessing import Pool
from match import notes as read
from fit import group
import melodyline.finder as F
from melodyline.carrier import carried
from melodyline.clues import note_clues
from melodyline.context import chances_around
from melodyline.notes import Notes
def ask(a):
    q, sung = a
    try: tc, sig = read(q)
    except Exception: return None
    if sum(map(len, tc.values())) > 12000: return None
    ks = sorted(tc, key=lambda k: -len(tc[k]))[:15]; players = [tc[k] for k in ks]
    if len(players) < 3 or not any(k in sung for k in ks): return None
    bar = sig[0] * 4 / sig[1]; K = lambda L: {(round(s * 8), p % 12) for s, d, p, v in L}
    truth = K([x for k in ks if k in sung for x in tc[k]]); bars = {int(s / 8 / bar) for s, _ in truth}
    def f1(melody):
        G = {k for k in K([players[a][i] for a, i in melody]) if int(k[0] / 8 / bar) in bars}
        return 2 * len(G & truth) / max(1, len(G) + len(truth))
    notes = Notes.of(players, sig)
    if notes.alone.all() or notes.players < 3: return None
    first, second = F._trees(); clues = note_clues(notes)
    chance = second.chance(chances_around(notes, first.chance(np.nan_to_num(clues, nan=F.MISSING))))
    plain = F._line(notes, carried(notes, chance, clues)); who = np.array([p for p, _ in notes.source])
    logit = np.log(np.clip(chance, 1e-6, 1 - 1e-6) / (1 - np.clip(chance, 1e-6, 1 - 1e-6)))
    every = np.array([x for p in players for x in p]); span = max(1, len({int(s / bar) for s in every[:, 0]}))
    parts = []
    for p, L in enumerate(players):
        A = np.array(L); on = who == p
        if not on.any(): parts.append(None); continue
        order = np.argsort(A[:, 0]); s, e = A[order, 0], A[order, 0] + A[order, 1]
        together = float(np.mean(s[1:] < e[:-1] - 1e-6)) if len(A) > 1 else 0.0
        parts.append([float(chance[on].mean()), float(logit[on].mean()), float(A[:, 2].mean() - every[:, 2].mean()), together,
                      len({int(x / bar) for x in A[:, 0]}) / span, len(A) / len(every), sum(a == p for a, _ in plain) / len(plain)])
    live = [p for p in range(len(players)) if parts[p]]; rank = {p: 1 + sum(parts[o][0] > parts[p][0] for o in live) for p in live}
    out = dict(q=q, group=group(q), plain=f1(plain), parts=[(parts[p] + [rank[p], len(live)], ks[p] in sung) for p in live])
    if out["group"] == "learn": return out
    others = [p for p in live if ks[p] not in sung]; right = max((p for p in live if ks[p] in sung), key=lambda p: len(players[p]))
    asked = {"right": right}
    if others:
        asked["hard"] = max(others, key=lambda p: parts[p][0]); asked["any"] = others[zlib.crc32(q.encode()) % len(others)]
    out["asked"] = {}
    for kind, p in asked.items():
        led = F._line(notes, carried(notes, F._leaning(chance, who == p), clues))
        out["asked"][kind] = (parts[p] + [rank[p], len(live)], f1(led))
    return out
if __name__ == "__main__":
    R = pickle.load(open(sys.argv[1], "rb")); J = [(q, {tuple(x) for x in R[q][2]}) for q, _ in pickle.load(open(sys.argv[2], "rb"))]
    print(len(J), flush=True)
    with Pool(3) as pool: O = [o for o in pool.imap_unordered(ask, J, chunksize=4) if o]
    pickle.dump(O, open(sys.argv[3], "wb")); print(len(O), {g: sum(o["group"] == g for o in O) for g in ("learn", "choose", "test")})
