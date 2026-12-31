"""Every song's notes, melodyline's chances and clues, and the techniques' clues, one .npz a song:
prep.py one <checked_hint folder> <out folder>        the reviewers' one-part songs
prep.py many parts.pkl lakh.pkl <out folder>          the Lakh test songs (from $MELODYLINE_WORK/final)
`key`, `quant` and `feats` are LStoM's (Kosta et al. 2022, MIT, copyright 2022 ByteDance Ltd. and/or its affiliates),
as in the reviewers' port."""
import csv, hashlib, os, sys
from multiprocessing import Pool
import numpy as np
from melodyline.clues import note_clues
from melodyline.context import chances_around
from melodyline.finder import MISSING, _trees
from melodyline.notes import Notes

MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]); MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
def key(pit, dur):
    h = np.bincount(np.asarray(pit, int) % 12, np.asarray(dur, float), 12); q = lambda x: np.nan_to_num(np.corrcoef(h, x)[0, 1])
    return max((q(np.roll(p, k)), k, m) for m, p in (("M", MAJ), ("m", MIN)) for k in range(12))
def quant(s, d):
    a, b = np.round(s * 8) / 8, np.round(s * 6) / 6; s2 = np.where(np.abs(s - a) <= np.abs(s - b), a, b); d = np.asarray(d, float).copy()
    for k in range(len(s)):
        n = next((s2[j] for j in range(k + 1, min(len(s), k + 400)) if s2[j] > s2[k] + 1e-9), None); q = np.round(d[k] * 4) / 4
        if n is None: d[k] = q
        else:
            e = s2[k] + d[k] - n; d[k] = min(n - s2[k], q) if e < -1e-9 else d[k] if abs(e) <= 1e-9 else n - s2[k] if e < .25 else q
    return s2, d
def feats(s, d, p, k, meas=4):
    s, d = quant(np.asarray(s, float), np.asarray(d, float)); p = np.asarray(p, int); e = s + d; lo = np.zeros(len(s)); hi = np.zeros(len(s)); act = []; o = np.argsort(s, kind="stable"); i = 0
    while i < len(o):
        j = i
        while j < len(o) and s[o[j]] == s[o[i]]: j += 1
        t = s[o[i]]; act = [x for x in act if e[x] > t] + [x for x in o[i:j] if e[x] > t]; P = np.unique(p[act]) if act else np.zeros(0, int)
        for x in o[i:j]:
            if e[x] <= t: continue
            q = int(np.searchsorted(P, p[x])); lo[x] = p[x] - P[q - 1] if q else 0; hi[x] = P[q + 1] - p[x] if q + 1 < len(P) else 0
        i = j
    sc = [0, 2, 4, 5, 7, 9, 11] if k[1] == "M" else [0, 2, 3, 5, 7, 8, 10]; return np.stack([p, d * 4, lo, hi, s % meas, np.isin((p - k[0]) % 12, sc)]).astype(np.float32)


def techniques(notes, chance, sig):
    """T1 (5 columns), T2 (6), T3 (5), a row a note."""
    q = 4 / sig[1]; s, d, p = notes.start * q, notes.dur * q, notes.pitch.astype(int); meas = sig[0] * q
    corr, tonic, mode = key(p, d); prof = np.roll(MAJ if mode == "M" else MIN, tonic)
    o = np.lexsort((p, s)); six = np.zeros((6, len(s)), np.float32); six[:, o] = feats(s[o], d[o], p[o], (tonic, mode), meas)
    t1 = np.stack([six[5], prof[p % 12] / prof.max(), (p - tonic) % 12, np.full(len(s), corr), np.full(len(s), mode == "M")])
    sure = chance >= 0.5
    if sure.sum() < 8: sure = chance >= np.quantile(chance, 0.9)
    bar = (s // meas).astype(int); mp, md = np.median(p[sure]), np.median(d[sure]); sb, spt = bar[sure], p[sure]
    near = np.array([np.median(x) if len(x := spt[np.abs(sb - b) <= 4]) else mp for b in range(bar.max() + 1)])
    place = np.round((s % meas) * 4).astype(int); pc = np.bincount(p[sure] % 12, minlength=12) / sure.sum()
    same = {}
    for a, b in zip(p[sure], place[sure]): same[a, b] = same.get((a, b), 0) + 1
    t3 = np.stack([p - mp, p - near[bar], np.log(np.maximum(d, 1e-3) / max(md, 1e-3)), pc[p % 12], np.array([same.get(k, 0) for k in zip(p, place)]) / sure.sum()])
    return np.vstack([t1, six, t3]).T.astype(np.float32)


def keep(out, name, kind, work, players, sig, truth_of):
    """Write a song; ``truth_of(notes)`` gives each note's 1, 0 or -1 in the order of ``notes``."""
    notes = Notes.of(players, sig); first, second = _trees(); clues = note_clues(notes); clean = np.nan_to_num(clues, nan=MISSING)
    initial = first.chance(clean); chance = second.chance(chances_around(notes, initial))
    np.savez_compressed(os.path.join(out, name + ".npz"), kind=kind, work=work, sig=sig, players=np.array([(i, *n) for i, P in enumerate(players) for n in P], float),
                        clues=clues.astype(np.float32), initial=initial, chance=chance, truth=truth_of(notes), new=techniques(notes, chance, sig))


def one(a):
    folder, out, row = a
    R = list(csv.DictReader(open(os.path.join(folder, "notes", row["file"] + ".csv")))); n, d = map(int, row["time_signature"].split("/")); q = d / 4
    part = [(float(r["start"]) * q, float(r["length"]) * q, int(r["pitch"]), int(r["loudness"])) for r in R]; y = np.array([int(r["melody"]) for r in R])
    keep(out, row["file"], row["kind"], row["work"], [part], (n, d), lambda notes: y[[i for _, i in notes.source]])


def many(a):
    out, q, sung = a
    try: tc, sig = notes_of(q)
    except Exception: return
    ks = sorted(tc, key=lambda k: -len(tc[k]))[:15]
    if sum(map(len, tc.values())) > 12000 or len(ks) < 3 or not any(k in sung for k in ks): return
    def truth(notes):
        y = np.array([ks[p] in sung for p, _ in notes.source], int); bar = (notes.start // notes.bar).astype(int)
        return np.where(np.isin(bar, bar[y == 1]), y, -1)
    keep(out, hashlib.sha1(q.encode()).hexdigest()[:12], "bands", song_of(q), [tc[k] for k in ks], tuple(sig), truth)


if __name__ == "__main__":
    out = sys.argv[-1]; os.makedirs(out, exist_ok=True)
    if sys.argv[1] == "one":
        with Pool(3) as p: p.map(one, [(sys.argv[2], out, r) for r in csv.DictReader(open(os.path.join(sys.argv[2], "songs.csv")))], chunksize=2)
    else:
        import pickle
        W = os.environ["MELODYLINE_WORK"]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [W + "/final", W + "/over/mini", os.path.join(HERE, "..", "..", "names", "round2"), os.path.join(HERE, "..", "..", "..", "sources")]
        from match import notes as notes_of
        from fit import group, song as song_of
        O = pickle.load(open(sys.argv[2], "rb")); R = pickle.load(open(sys.argv[3], "rb")); os.chdir(W + "/m101")
        with Pool(3) as p: p.map(many, [(out, q, {tuple(x) for x in R[q][2]}) for q, _ in O if group(q) == "test"], chunksize=2)
