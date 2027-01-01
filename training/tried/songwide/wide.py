"""The songs' pictures for round 19: wide.py <base of the rows> <data.pkl> ...   (after fit11.py rows, with the same data files)
Keeps beside the rows: <base>.axes (the scale, the axes, each version's place on them) and <base>.wide.npy (each row's place, in the rows' order)."""
import os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "fit")]

SHARE = 0.9  # of the pictures' variance, what the axes keep


def picture(clues):
    """A song as the model sees it: of each clue over the song's notes, the mean, the spread and the share missing (-99 is missing)."""
    there = clues != -99.0; n = np.maximum(there.sum(0), 1); mean = np.where(there, clues, 0).sum(0) / n
    return np.r_[mean, np.sqrt(np.where(there, (clues - mean) ** 2, 0).sum(0) / n), 1 - there.mean(0)]


def place(kept, clues):
    """Where a song of these clues (-99 for missing) is on the kept axes."""
    scale, axes = kept[:2]; return axes.transform(scale.transform([picture(clues)]))[0].astype(np.float32)


class Told:
    """Trees that are given a song's place on the axes beside their own clues. The first of a pair finds the place from the song's clues; the second uses the same."""

    def __init__(self, trees, kept, where): self.trees, self.kept, self.where = trees, kept, where

    def predict_proba(self, X):
        if X.shape[1] == 412: self.where[:] = [place(self.kept, X)]
        return self.trees.predict_proba(np.hstack([X, np.tile(self.where[0], (len(X), 1))]))


def told(pair, kept):
    """A pair of first and second trees taught with the axes, as a pair that takes the clues alone (a song at a time, its clues with -99 for missing)."""
    where = [None]; return Told(pair[0], kept, where), Told(pair[1], kept, where)


if __name__ == "__main__":
    import fit11, fit2
    from fit11 import clean, fold, used
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler
    fit2.CAPS.update({k: 1 for k in "lied orch pdmx band duo pair few many lakh ens flat cho real".split()}); base, files = sys.argv[1], sys.argv[2:]
    S = []
    for f in files: S += [picture(clean(d[5])) for d in used(f)]
    S = np.array(S); scale = StandardScaler().fit(S); axes = PCA(SHARE, random_state=0).fit(scale.transform(S)); Z = axes.transform(scale.transform(S)).astype(np.float32)
    T = pickle.load(open(base + ".songs", "rb")); assert len(T) == len(Z)
    F = np.concatenate([np.full(len(d[4]), fold(d[0]), np.int8) for d in T]); o = np.argsort(F, kind="stable")
    np.save(base + ".wide.npy", np.repeat(Z, [len(d[4]) for d in T], axis=0)[o]); pickle.dump((scale, axes, Z), open(base + ".axes", "wb"))
    print(len(Z), "versions", Z.shape[1], "axes", flush=True)
