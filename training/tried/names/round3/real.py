"""The files with a really named part, read and judged by the library: real.py named.pkl lakh.pkl out.jsonl  (from $MELODYLINE_WORK/final)

Each file's line is written as it comes, and a second run goes on where the first stopped.
"""
import json, os, sys, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "round2")]
from multiprocessing import Pool
from test import song
from fit import group
if __name__ == "__main__":
    named = [o[0] for o in pickle.load(open(sys.argv[1], "rb"))]; R = pickle.load(open(sys.argv[2], "rb")); out = os.path.abspath(sys.argv[3])
    T = [json.loads(line) for line in open(out)] if os.path.exists(out) else []; done = {o[0] for o in T}
    os.chdir(os.environ["MELODYLINE_WORK"] + "/m101")
    with Pool(3) as p, open(out, "a") as f:
        for o in p.imap_unordered(song, [(q, {tuple(x) for x in R[q][2]}) for q in named if q not in done]):
            if o: T.append([o[0], bool(o[1]), bool(o[2]), o[3] if o[3] is None else bool(o[3]), float(o[4]), float(o[5])]); f.write(json.dumps(T[-1]) + "\n"); f.flush()
    T = [o for o in T if o[1]]
    for name, K in (("all with a named part", T), ("the name is the singer's", [o for o in T if o[3]]), ("the name is not", [o for o in T if not o[3]]), ("not test songs", [o for o in T if group(o[0]) != "test"])):
        v = 100 * np.array([(o[4], o[5]) for o in K]); print(f"{name:26}{len(K):4}  no hint {v[:, 0].mean():6.2f}  with the names {v[:, 1].mean():6.2f}  hint used {sum(o[2] for o in K)}")
