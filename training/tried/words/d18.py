"""The scores labelled by their words as a data file of the training: d18.py <folder of PDMX .json> <built folder of build.py> d18.pkl
A record is (song, kind, notes, y, beats in a bar, clues), as training/README.md says."""
import glob, importlib.util, json, os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from work import CODE  # noqa: F401  (puts the training's folders on the path)
import numpy as np
from base import feats2
spec = importlib.util.spec_from_file_location("words_build", os.path.join(HERE, "build.py")); words_build = importlib.util.module_from_spec(spec); spec.loader.exec_module(words_build)  # training/data has a build.py too
labelled = words_build.labelled

if __name__ == "__main__":
    out = []
    for p in sorted(glob.glob(sys.argv[2] + "/*.npz")):
        name = os.path.basename(p)[:-4]; d = json.load(open(f"{sys.argv[1]}/{name}.json")); N, _, T = labelled(d); sig = d["time_signatures"][0] if d["time_signatures"] else dict(numerator=4, denominator=4)
        bar = sig["numerator"] * 4 / sig["denominator"]; N = np.array([(*n, 0) for n in N], float); out.append((f"words:{name}", "words:T", N, T.astype(np.int8), bar, np.asarray(feats2(N, bar), np.float32)))
    pickle.dump(out, open(sys.argv[3], "wb"), 4); print(len(out), "scores", sum(len(d[3]) for d in out), "notes", sum(int((d[3] >= 0).sum()) for d in out), "with an answer")
