"""The models of RULES.md, each on every one-part song: fit.py <built folder> <pop learning folder> <one-part test folder> out.jsonl [model]
With a model's name, that model is taught and kept beside out.jsonl (each in a run of its own: 15 GB is not enough for the three together); without, the kept models score the songs.
Each line: a song, 1.3.0's F1 ("plain"), and for each model its own line's F1 ("own") and the checked hint's ("hint": R1, strength 2, check 0.2)."""
import glob, json, os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "alike"), os.path.join(HERE, "..", "lstom")]
from ask import f1, odds
from fit import around, read, taught
from melodyline.carrier import carried
from melodyline.finder import _line
from melodyline.notes import Notes

MELODY, STRENGTH, CHECK = 30, 2, 0.2


def score(path, labelling):
    z = np.load(path); P = z["players"]
    return dict(name=os.path.basename(path)[:-4], notes=Notes.of([[(s, d, int(p), int(v)) for _, s, d, p, v in P]], tuple(int(x) for x in z["sig"])), clues=np.nan_to_num(z["clues"], nan=-99.0), truth=z[labelling])


if __name__ == "__main__":
    RECIPES = {"WE": ("E", False), "WT": ("T", False), "WT+P": ("T", True)}; kept = lambda name: f"{sys.argv[4]}.{name}.pkl"
    if len(sys.argv) > 5:
        name = sys.argv[5]; labelling, pop = RECIPES[name]; built = sorted(glob.glob(sys.argv[1] + "/*.npz")); built = [built[i] for i in np.random.default_rng(0).permutation(len(built))]
        L = [s for s in (score(p, labelling) for p in built) if (s["truth"] == 1).sum() >= MELODY]
        if pop: P = [read(p) for p in sorted(glob.glob(sys.argv[2] + "/*.npz"))]; L = [x for pair in zip(L, P) for x in pair] + P[len(L):] + L[len(P):]  # the two kinds in turn, so that each half holds both
        pickle.dump(taught(L), open(kept(name), "wb")); print(name, len(L), "songs", flush=True); sys.exit()
    models = {name: pickle.load(open(kept(name), "rb")) for name in RECIPES}
    with open(sys.argv[4], "w") as f:
        for path in sorted(glob.glob(sys.argv[3] + "/*.npz")):
            s = read(path); z = np.load(path); truth = s["truth"]; src = {x: i for i, x in enumerate(s["notes"].source)}
            def line(c):
                got = np.zeros(len(truth), bool); got[[src[x] for x in _line(s["notes"], carried(s["notes"], c, s["raw"]))]] = True; return got
            plain = line(z["chance"]); o = {"file": s["name"], "kind": s["kind"], "work": str(z["work"]), "plain": f1(plain, truth)}
            for name, (first, second) in models.items():
                p = second.predict_proba(around(s, first.predict_proba(s["clues"])[:, 1]))[:, 1]; marks = p > 0.5; used = bool(plain.any() and marks[plain].mean() >= CHECK)
                o[name] = {"own": f1(line(p), truth), "used": used, "hint": f1(line(1 / (1 + np.exp(-(odds(z["chance"]) + STRENGTH * marks)))), truth) if used else o["plain"]}
            f.write(json.dumps(o, default=float) + "\n"); f.flush()
