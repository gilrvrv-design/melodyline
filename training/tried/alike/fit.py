"""The models of RULES.md, each taught and scored on the 61 test songs: fit.py <pop training folder> <one-part folder of lstom/techniques/prep.py> out.json [model ...]"""
import glob, json, os, sys
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from melodyline.carrier import carried
from melodyline.context import chances_around
from melodyline.finder import _line
from melodyline.notes import Notes


def read(path):
    z = np.load(path); P = z["players"]; sig = tuple(int(x) for x in z["sig"]) if "sig" in z else (4, 4)
    return dict(name=os.path.basename(path)[:-4], kind=str(z["kind"]) if "kind" in z else "pop_piano", notes=Notes.of([[(s, d, int(p), int(v)) for _, s, d, p, v in P]], sig),
                clues=np.nan_to_num(z["clues"], nan=-99.0), raw=z["clues"] if "kind" in z else None, truth=z["truth"])
trees = lambda X, y: HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=1.0, early_stopping=False, random_state=0).fit(X, y)
around = lambda s, initial: np.nan_to_num(chances_around(s["notes"], initial), nan=-99.0)
def stack(L, of): X = np.vstack([of(s) for s in L]); y = np.concatenate([s["truth"] for s in L]); return X[y >= 0], y[y >= 0]


def taught(L):
    """First and second trees from the songs ``L``; the second learn from first chances given by trees that did not see the song.
    The songs' clues are put in one array (a file in MELODYLINE_SCRATCH, if that is set), and each song then reads its rows of it, to save memory."""
    at = np.cumsum([0] + [len(s["truth"]) for s in L]); shape = (at[-1], L[0]["clues"].shape[1]); unseen = {}
    big = np.lib.format.open_memmap(os.environ["MELODYLINE_SCRATCH"] + "/clues.npy", "w+", np.float32, shape) if "MELODYLINE_SCRATCH" in os.environ else np.empty(shape, np.float32)  # on disk where memory is short
    for s, a, b in zip(L, at, at[1:]): big[a:b] = s.pop("clues"); s["clues"] = big[a:b]  # one song at a time: two copies of all the clues do not fit
    y = np.concatenate([s["truth"] for s in L]); ok = y >= 0; half = np.repeat(np.arange(len(L)) % 2, np.diff(at))
    for h in (0, 1):
        m = trees(big[ok & (half != h)], y[ok & (half != h)])
        for s in L[h::2]: unseen[s["name"]] = m.predict_proba(s["clues"])[:, 1]
    return trees(big if ok.all() else big[ok], y[ok]), trees(*stack(L, lambda s: around(s, unseen[s["name"]])))


def f1(s, model):
    first, second = model; chance = second.predict_proba(around(s, first.predict_proba(s["clues"])[:, 1]))[:, 1]
    got = np.zeros(len(s["truth"]), bool); src = {x: i for i, x in enumerate(s["notes"].source)}
    got[[src[x] for x in _line(s["notes"], carried(s["notes"], chance, s["raw"]))]] = True
    y = s["truth"]; got &= y >= 0; return 2 * (got & (y == 1)).sum() / max(1, got.sum() + (y == 1).sum())


if __name__ == "__main__":
    pop = [read(p) for p in sorted(glob.glob(sys.argv[1] + "/*.npz"))]; pop = [pop[i] for i in np.random.default_rng(0).permutation(len(pop))]
    one = [read(p) for p in sorted(glob.glob(sys.argv[2] + "/*.npz"))]; test = [s for s in one if s["kind"] == "pop_piano"]; others = [s for s in one if s["kind"] != "pop_piano"]
    out = {s["name"]: {} for s in one}
    only = sys.argv[4:]  # the models to teach; all if none is named (A848 needs a run of its own: 15 GB is not enough beside the others)
    for name, L in (("A100", pop[:100]), ("A300", pop[:300]), ("B300", (lambda L: [L[i] for i in np.random.default_rng(1).permutation(len(L))])(pop[:300] + others)), ("A848", pop)):
        if only and name not in only: continue
        m = taught(L)
        for s in test + (others if name.startswith("A") else []): out[s["name"]][name] = f1(s, m)
        print(name, len(L), "songs", round(100 * np.mean([out[s["name"]][name] for s in test]), 2), flush=True)
        json.dump(out, open(sys.argv[3], "w"), default=float)
