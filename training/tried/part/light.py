"""The practice files without their clues: light.py <out.pkl> <records.pkl>...  -> (file, song id, kind, notes float32, y int8, bar)"""
import sys, os, pickle, gc, numpy as np
out = []
for f in sys.argv[2:]:
    D = pickle.load(open(f, "rb")); n = 0
    for d in D:
        N = np.asarray(d[2], np.float32)
        if str(d[1]).startswith("dev") or len(np.unique(N[:, 4])) < 2: continue
        out.append((os.path.basename(f), d[0], d[1], N, np.asarray(d[3]).astype(np.int8), float(d[4]))); n += 1
    print(f, len(D), n, flush=True); del D; gc.collect()
pickle.dump(out, open(sys.argv[1], "wb"))
