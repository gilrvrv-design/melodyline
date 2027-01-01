"""PDMX's piano scores with words, labelled by the words: build.py <folder of PDMX .json> <one-part test folder> <out folder>"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np
from melodyline.clues import note_clues
from melodyline.notes import Notes

NOTES, MELODY, SHARED, RUN = 200, 30, 0.5, 8


def labelled(d):
    """The score's notes as (start, length, pitch, loudness) in beats, and each note's label under E and under T."""
    t = d["tracks"][0]; q = d["resolution"]; N = sorted((n["time"], n["pitch"], n["duration"], n["velocity"]) for n in t["notes"] if not n["is_grace"] and n["duration"] > 0)
    words = {w["time"] for w in t["lyrics"]}; at = {}
    for i, n in enumerate(N): at.setdefault(n[0], []).append(i)
    E = np.full(len(N), -1); T = np.full(len(N), -1); until = 0  # until: when the last note of a word's moment ends
    for time in sorted(at):
        here = at[time]
        if time in words:
            if len(here) == 1: E[here] = T[here] = 1
            else: T[here] = 0; T[here[-1]] = 1
            until = max(until, max(N[i][0] + N[i][2] for i in here))
        elif time < until: E[here] = T[here] = 0
    return [(a / q, du / q, p, v) for a, p, du, v in N], E, T


def runs(pitches): return {tuple(pitches[i:i + RUN]) for i in range(len(pitches) - RUN + 1)}


def one(a):
    q, out, tests = a; d = json.load(open(q)); N, E, T = labelled(d)
    if len(N) < NOTES or (T == 1).sum() < MELODY: return "short"  # a score is kept for a labelling that gives it MELODY melody notes; T gives no fewer than E
    mine = runs([int(n[2]) for n in N])
    if any(len(mine & r) >= SHARED * len(mine) for r in tests): return "a test song"
    sig = d["time_signatures"][0] if d["time_signatures"] else dict(numerator=4, denominator=4); notes = Notes.of([N], (sig["numerator"], sig["denominator"])); o = [i for _, i in notes.source]
    np.savez_compressed(os.path.join(out, os.path.basename(q)[:-5] + ".npz"), players=np.array([(0, *n) for n in N], float), sig=np.array([sig["numerator"], sig["denominator"]]),
                        clues=note_clues(notes).astype(np.float32), E=E[o], T=T[o])
    return "kept"


if __name__ == "__main__":
    out = sys.argv[3]; os.makedirs(out, exist_ok=True); tests = []
    for p in sorted(glob.glob(sys.argv[2] + "/*.npz")): P = np.load(p)["players"]; tests.append(runs([int(x) for x in P[np.lexsort((P[:, 3], P[:, 1])), 3]]))
    with Pool(3) as p: got = p.map(one, [(q, out, tests) for q in sorted(glob.glob(sys.argv[1] + "/*.json"))], chunksize=4)
    print({k: got.count(k) for k in set(got)}, "of them for E:", sum((np.load(p)["E"] == 1).sum() >= MELODY for p in glob.glob(out + "/*.npz"))); E = T = n = 0
    for p in glob.glob(out + "/*.npz"): z = np.load(p); n += len(z["E"]); E += np.bincount(z["E"] + 1, minlength=3); T += np.bincount(z["T"] + 1, minlength=3)
    print("notes", n, "E: not known, not melody, melody", E, "T:", T)
