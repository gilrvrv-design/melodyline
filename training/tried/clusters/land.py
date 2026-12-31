"""Where piano files from elsewhere fall among the clusters: land.py <pool folder> <out folder> <tag> <how many> <folder of .mid>
Each file is read as one part in 4/4 with its own loudness; its clues are kept in the out folder. No truth is needed."""
import glob, os, pickle, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mido, numpy as np
from melodyline.clues import note_clues
from melodyline.notes import Notes


def read(q):
    """A file's notes as (start, length, pitch, loudness) in beats, in one part."""
    m = mido.MidiFile(q, clip=True); N = []
    for tr in m.tracks:
        t = 0; on = {}
        for x in tr:
            t += x.time
            if x.type == "note_on" and x.velocity and x.channel != 9: on.setdefault(x.note, []).append((t, x.velocity))
            elif x.type in ("note_on", "note_off") and on.get(x.note): a, v = on[x.note].pop(0); N.append((a / m.ticks_per_beat, max(t - a, 1) / m.ticks_per_beat, x.note, v))
    return sorted(N, key=lambda n: (n[0], n[2]))


def one(a):
    q, out = a; path = os.path.join(out, os.path.basename(os.path.dirname(q)) + "__" + os.path.basename(q)[:-4] + ".npz")
    if not os.path.exists(path):
        N = read(q)
        if len(N) < 50: return None
        np.savez_compressed(path, players=np.array([(0, *n) for n in N], float), clues=note_clues(Notes.of([N], (4, 4))).astype(np.float32))
    return path


if __name__ == "__main__":
    from fit import picture
    d, out, tag, most = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); os.makedirs(out, exist_ok=True)
    Q = sorted(glob.glob(sys.argv[5] + "/**/*.mid", recursive=True)); Q = [Q[i] for i in sorted(np.random.default_rng(0).permutation(len(Q))[:most])]
    with Pool(3) as p: paths = [x for x in p.map(one, [(q, out) for q in Q], chunksize=2) if x]
    scale, axes, mix = pickle.load(open(d + "/sorter.pkl", "rb")); loud, qs, qa, qm, _ = pickle.load(open(d + "/quiet.pkl", "rb")); keep = np.tile(~loud, 3)
    P = np.array([picture(np.nan_to_num(np.load(x)["clues"], nan=-99.0)) for x in paths])
    with_loud = mix.predict(axes.transform(scale.transform(P))); without = qm.predict(qa.transform(qs.transform(P[:, keep])))
    pickle.dump((paths, with_loud, without), open(os.path.join(out, tag + ".pkl"), "wb"))
    print(tag, len(paths), "files; with loudness:", dict(zip(*np.unique(with_loud, return_counts=True))), "; without:", dict(zip(*np.unique(without, return_counts=True))))
    for g in sorted({os.path.basename(x).split("__")[0] for x in paths}):
        w = np.array([os.path.basename(x).split("__")[0] == g for x in paths]); print("  ", g, w.sum(), dict(zip(*np.unique(with_loud[w], return_counts=True))), "|", dict(zip(*np.unique(without[w], return_counts=True))))
