"""Round 18's trees against 1.3.0's, melodyline's own line on every test song: score18.py <trees.npz> <one-part folder> <several-parts folder> out.json
Each song: its kind and work, and the F1 of the melody found with the shipped trees ("1.3.0") and with the given ones ("r18"); the carrier's own trees are the shipped ones for both. Then the mean per kind and the difference's interval."""
import glob, json, os, sys
import numpy as np
from melodyline import finder
from melodyline.notes import Notes
from melodyline.trees import Trees

DRAWS = 10_000


def f1(melody, place, truth):
    """F1 of a melody, as (player, index), against the notes' labels (1 melody, 0 not, -1 not judged); ``place``: each (player, index)'s row."""
    got = np.zeros(len(truth), bool); got[[place[x] for x in melody]] = True
    got &= truth >= 0; return 2 * (got & (truth == 1)).sum() / max(1, got.sum() + (truth == 1).sum())


def song(path):
    """A test song's players and time signature, each note's row among the labels (they are in melodyline's order of notes), the labels, the file."""
    z = np.load(path); P = z["players"]; sig = tuple(int(x) for x in z["sig"])
    players = [[(s, d, int(p), int(v)) for i, s, d, p, v in P if i == q] for q in range(int(P[:, 0].max()) + 1)]
    return players, sig, {x: i for i, x in enumerate(Notes.of(players, sig).source)}, z["truth"], z


if __name__ == "__main__":
    shipped = finder._trees()
    with np.load(sys.argv[1]) as kept: new = Trees.kept(kept, "first"), Trees.kept(kept, "second")
    out = []
    for path in sorted(glob.glob(sys.argv[2] + "/*.npz")) + sorted(glob.glob(sys.argv[3] + "/*.npz")):
        players, sig, place, truth, z = song(path); o = dict(file=os.path.basename(path)[:-4], kind=str(z["kind"]), work=str(z["work"]))
        for name, trees in (("1.3.0", shipped), ("r18", new)):
            finder._trees = lambda trees=trees: trees; o[name] = f1(finder.find_melody(players, sig), place, truth)
        out.append(o)
    json.dump(out, open(sys.argv[4], "w"), default=float); r = np.random.default_rng(0)
    for kind in sorted({o["kind"] for o in out}):
        a = np.array([[o["1.3.0"], o["r18"]] for o in out if o["kind"] == kind]) * 100; d = a[:, 1] - a[:, 0]
        lo, hi = np.percentile(d[r.integers(0, len(d), (DRAWS, len(d)))].mean(1), [2.5, 97.5])
        print(f"{kind:18} {len(a):4} songs  1.3.0 {a[:, 0].mean():.2f}  r18 {a[:, 1].mean():.2f}  {d.mean():+.2f} ({lo:+.2f} to {hi:+.2f})")
