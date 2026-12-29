"""The files with a really named part, read and judged by the library: real.py parts.pkl lakh.pkl out.pkl  (from $MELODYLINE_WORK/final)"""
import os, sys, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "round2")]
from multiprocessing import Pool
from test import song
from fit import group
if __name__ == "__main__":
    O = pickle.load(open(sys.argv[1], "rb")); R = pickle.load(open(sys.argv[2], "rb"))
    os.chdir(os.environ["MELODYLINE_WORK"] + "/m101")
    with Pool(3) as p: T = [o for o in p.map(song, [(q, {tuple(x) for x in R[q][2]}) for q, _ in O], chunksize=4) if o and o[1]]
    pickle.dump(T, open(sys.argv[3], "wb"))
    for name, K in (("all with a named part", T), ("the name is the singer's", [o for o in T if o[3]]), ("the name is not", [o for o in T if not o[3]]), ("not test songs", [o for o in T if group(o[0]) != "test"])):
        v = 100 * np.array([(o[4], o[5]) for o in K]); print(f"{name:26}{len(K):4}  no hint {v[:, 0].mean():6.2f}  with the names {v[:, 1].mean():6.2f}  hint used {sum(o[2] for o in K)}")
