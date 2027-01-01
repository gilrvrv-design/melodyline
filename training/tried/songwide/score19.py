"""Round 19's trees against 1.3.0's on every test song: score19.py <trees.npz> <the kept axes> <one-part folder> <several-parts folder> out.json
The library's own steps (finder.find_led without a hint), the song's place on the axes beside the clues of both passes; the carrier's and the duets' trees are the shipped ones."""
import glob, json, os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "words")]
from score18 import DRAWS, f1, song
from wide import place
from melodyline import finder
from melodyline.carrier import carried
from melodyline.clues import note_clues
from melodyline.context import chances_around
from melodyline.duets import duet_chance
from melodyline.notes import Notes
from melodyline.trees import Trees


def melody(players, sig, first, second, kept):
    notes = Notes.of(players, sig)
    if notes.alone.all(): return notes.source
    clues = note_clues(notes); clean = np.nan_to_num(clues, nan=finder.MISSING); z = np.tile(place(kept, clean), (len(clean), 1))
    initial = first.chance(np.hstack([clean, z])); context = chances_around(notes, initial); chance = second.chance(np.hstack([context, z]))
    return finder._line(notes, duet_chance(notes, clean, initial, context, chance) if notes.players == 2 else carried(notes, chance, clues))


if __name__ == "__main__":
    with np.load(sys.argv[1]) as a: first, second = Trees.kept(a, "first"), Trees.kept(a, "second")
    kept = pickle.load(open(sys.argv[2], "rb")); out = []
    for path in sorted(glob.glob(sys.argv[3] + "/*.npz")) + sorted(glob.glob(sys.argv[4] + "/*.npz")):
        players, sig, at, truth, z = song(path)
        out.append({"file": os.path.basename(path)[:-4], "kind": str(z["kind"]), "work": str(z["work"]), "1.3.0": f1(finder.find_melody(players, sig), at, truth), "r19": f1(melody(players, sig, first, second, kept), at, truth)})
    json.dump(out, open(sys.argv[5], "w"), default=float); r = np.random.default_rng(0)
    for kind in sorted({o["kind"] for o in out}):
        a = np.array([[o["1.3.0"], o["r19"]] for o in out if o["kind"] == kind]) * 100; d = a[:, 1] - a[:, 0]
        lo, hi = np.percentile(d[r.integers(0, len(d), (DRAWS, len(d)))].mean(1), [2.5, 97.5])
        print(f"{kind:18} {len(a):4} songs  1.3.0 {a[:, 0].mean():.2f}  r19 {a[:, 1].mean():.2f}  {d.mean():+.2f} ({lo:+.2f} to {hi:+.2f})")
