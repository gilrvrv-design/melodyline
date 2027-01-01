"""Pop1K7 labelled by the pop cluster's trees: label.py <folder of .mid> <the pop cluster's model.pkl> <one-part test folder> <out folder>
A kept piece is an .npz of its notes (players), the labels (truth: 1, 0, -1) and the chances; RULES.md says which are kept."""
import glob, os, pickle, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "clusters"))
import numpy as np
from land import read
from melodyline.carrier import carried
from melodyline.clues import note_clues
from melodyline.context import chances_around
from melodyline.finder import _line
from melodyline.notes import Notes

NOTES, SURE, LOW, HIGH, MELODY, SHARED, RUN = 200, 0.9, 0.2, 0.8, 30, 0.5, 8


def runs(pitches):
    """Every run of RUN notes, as steps from its first note."""
    return {tuple(p - pitches[i] for p in pitches[i:i + RUN]) for i in range(len(pitches) - RUN + 1)}


def one(a):
    q, model, tests, out = a; first, second = model
    try: N = read(q)
    except Exception: return "not read"
    if len(N) < NOTES: return "short"
    notes = Notes.of([N], (4, 4)); clues = note_clues(notes)
    chance = second.predict_proba(np.nan_to_num(chances_around(notes, first.predict_proba(np.nan_to_num(clues, nan=-99.0))[:, 1]), nan=-99.0))[:, 1]
    sure = (chance <= LOW) | (chance >= HIGH)
    if sure.mean() < SURE: return "not sure"
    at = {x: i for i, x in enumerate(notes.source)}; line = sorted(at[x] for x in _line(notes, carried(notes, chance, clues)))
    if len(line) < MELODY: return "little melody"
    mine = runs([int(notes.pitch[i]) for i in line])
    if any(len(mine & r) >= SHARED * len(mine) for r in tests): return "a test song"
    truth = np.zeros(len(chance), np.int8); truth[line] = 1; truth[~sure] = -1; order = [notes.source[i][1] for i in range(len(chance))]  # the labels are in the library's order of notes, the rows in the file's
    rows = np.empty(len(chance), np.int8); rows[order] = truth; c = np.empty(len(chance), np.float32); c[order] = chance
    np.savez_compressed(os.path.join(out, os.path.basename(q)[:-4] + ".npz"), players=np.array([(0, *n) for n in N], float), truth=rows, chance=c); return "kept"


if __name__ == "__main__":
    model = pickle.load(open(sys.argv[2], "rb")); out = sys.argv[4]; os.makedirs(out, exist_ok=True); tests = []
    for p in sorted(glob.glob(sys.argv[3] + "/pop_piano*.npz")):
        z = np.load(p); P = z["players"]; n = Notes.of([[(s, d, int(x), int(v)) for _, s, d, x, v in P]], tuple(int(x) for x in z["sig"])); tests.append(runs([int(x) for x in n.pitch[z["truth"] == 1]]))
    with Pool(3) as p: got = p.map(one, [(q, model, tests, out) for q in sorted(glob.glob(sys.argv[1] + "/*.mid"))], chunksize=4)
    print({k: got.count(k) for k in sorted(set(got))}, flush=True)
