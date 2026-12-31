"""The drawn notes of every learning file, with the file's shape: pool.py <folder of d*.pkl> <pop learning folder> <out folder>"""
import glob, hashlib, os, pickle, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import shape

fold = lambda i: int(hashlib.md5(str(i).encode()).hexdigest(), 16) % 2  # a song's every version in one half, as fit11.fold
if __name__ == "__main__":
    out = sys.argv[3]; os.makedirs(out, exist_ok=True); X, Y, R, M = [], [], [], []
    def keep(source, at, song, kind, N, y, clues, draw):
        j = np.flatnonzero(y >= 0)
        if len(j) < 20: return
        j = np.sort(np.random.default_rng(len(M)).permutation(j)[:draw])
        X.append(np.nan_to_num(np.asarray(clues[j], np.float32), nan=-99.0)); Y.append(y[j].astype(np.int8)); R.append(np.full(len(j), len(M), np.int32))
        M.append(dict(source=source, at=at, song=str(song), kind=kind, fold=fold(song), shape=shape(N[:, 0], N[:, 1], N[:, 2], N[:, 4]), rows=j))
    for f in sorted(f for f in glob.glob(sys.argv[1] + "/d*.pkl") if re.fullmatch(r"d(|2|5|6|8|9_\d+|10_\d+|14_\d+)\.pkl", os.path.basename(f))):  # round 14's files, what 1.3.0 learned from
        for at, (song, kind, N, y, bar, clues) in enumerate(pickle.load(open(f, "rb"))):
            if kind[:3] != "dev": keep(os.path.basename(f), at, song, kind, np.asarray(N, float), np.asarray(y), clues, 120)
        print(os.path.basename(f), len(M), sum(map(len, Y)), flush=True)
    for f in sorted(glob.glob(sys.argv[2] + "/*.npz")):
        z = np.load(f); P = z["players"]; keep("pop", os.path.basename(f), "pop909-" + os.path.basename(f)[:3], "pop1:one", np.column_stack([P[:, 1:5], P[:, 0]]), z["truth"], z["clues"], 400)
    np.save(out + "/X.npy", np.concatenate(X)); np.save(out + "/y.npy", np.concatenate(Y)); np.save(out + "/rec.npy", np.concatenate(R)); pickle.dump(M, open(out + "/meta.pkl", "wb"))
    print("files", len(M), "notes", sum(map(len, Y)))
