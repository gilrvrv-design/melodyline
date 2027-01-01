"""The pieces labelled by the model as a data file of the training: d20.py <folder of label.py> d20.pkl
A record is (song, kind, notes, y, beats in a bar, clues), as training/README.md says."""
import glob, os, pickle, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from work import CODE  # noqa: F401  (puts the training's folders on the path)
import numpy as np
from base import feats2


def record(p):
    z = np.load(p); P = z["players"]; N = np.column_stack([P[:, 1:5], P[:, 0]]); return (f"self:{os.path.basename(p)[:-4]}", "self:pop", N, z["truth"], 4.0, np.asarray(feats2(N, 4.0), np.float32))


if __name__ == "__main__":
    with Pool(3) as q: out = q.map(record, sorted(glob.glob(sys.argv[1] + "/*.npz")), chunksize=4)
    pickle.dump(out, open(sys.argv[2], "wb"), 4); print(len(out), "pieces", sum(len(d[3]) for d in out), "notes", sum(int((d[3] >= 0).sum()) for d in out), "with an answer", sum(int((d[3] == 1).sum()) for d in out), "melody")
