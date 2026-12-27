"""melodyline on the Simonetta et al. (ISMIR 2019) public sets, scored as the paper's code
does: per note, precision/recall/F1 per piece, mean over pieces. Also their skyline, to
check the pieces and scoring match the published files."""
import sys, glob, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, Holder
import numpy as np
from melodyline import find_melody

D = sys.argv[1]

def meter(ts):
    """(numerator, denominator) dug out of the held music21 object, or None."""
    seen = set()
    def walk(o, depth=0):
        if id(o) in seen or depth > 6: return None
        seen.add(id(o))
        s = getattr(o, "state", None)
        if isinstance(s, dict):
            if "_numerator" in s and "_denominator" in s and s["_numerator"]:
                return int(s["_numerator"]), int(s["_denominator"])
            for v in s.values():
                for e in (v if isinstance(v, (list, tuple)) else [v]):
                    if isinstance(e, Holder):
                        r = walk(e, depth + 1)
                        if r: return r
        return None
    return walk(ts)

def piece(path):
    x = load(path)
    if isinstance(x, dict):
        return x["pitch"], x["onset"], x["duration"], x["soprano"], meter(x["timesignature"])
    return x["pitch"], x["onset"], x["duration"], x["soprano"], None

def skyline(pitch, onset):
    """skyline_notelists of the paper's repository, as written there."""
    order = np.argsort(onset, kind="stable")
    out = np.zeros(len(pitch), int); prev = 99999999999; high = 0; mi = 0
    for i in order:
        if onset[i] > prev:
            out[mi] = 1; high = pitch[i]; mi = i
        elif pitch[i] > high:
            high = pitch[i]; mi = i
        prev = onset[i]
    return out

def prf(true, pred):
    tp = int((true & pred).sum()); p = tp / max(pred.sum(), 1); r = tp / max(true.sum(), 1)
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)

rows = []
for path in sorted(glob.glob(D + "/**/*.bz", recursive=True)):
    pitch, onset, dur, sop, ts = piece(path)
    true = np.asarray(sop) == 1
    if not true.any(): continue
    sig = ts if ts and ts[1] in (1, 2, 4, 8, 16) and 0 < ts[0] < 33 else (4, 4)
    k = sig[1] / 4.0  # quarter notes to beats of the signature
    notes = [(float(o) * k, max(float(d), 1 / 32) * k, int(p), 64) for p, o, d in zip(pitch, onset, dur)]
    found = find_melody([notes], sig)
    pred = np.zeros(len(notes), bool); pred[[i for _, i in found]] = True
    rows.append({"piece": os.path.relpath(path, D), "notes": len(notes), "melody": int(true.sum()),
                 "ts": ts, "ml": prf(true, pred), "sky": prf(true, skyline(np.asarray(pitch), np.asarray(onset)) == 1)})
    print(rows[-1]["piece"], len(notes), ts, "ml %.3f sky %.3f" % (rows[-1]["ml"][2], rows[-1]["sky"][2]), flush=True)
json.dump(rows, open(sys.argv[2], "w"))
for name in ("ml", "sky"):
    a = np.array([r[name] for r in rows]); print(name, len(rows), "P %.4f R %.4f F %.4f" % tuple(a.mean(0)))
