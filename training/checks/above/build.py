"""The "part above" pieces: each candidate read, its tune's believed melody matched onto it, the rules applied, each
piece described from its key. build.py -> pieces.pkl, build.log. Nothing here runs a model."""
import sys, os, json, pickle, collections, numpy as np
SC = "/tmp/claude-0/s/910613016544/scratchpad/simple/code"; sys.path.insert(0, SC)
import matchx, readx, build as B
from multiprocessing import Pool
A = "/tmp/claude-0/s/910613016544/scratchpad/above/"; MODERN = ("g:fly me to the moon", "g:moon river", "g:the christmas song")
def one(a):
    x, lines = a; base = dict(tune=x["tune"], file=x["path"], title=x["title"]); out = lambda why: dict(base, out=why)
    key, v = readx.one((os.path.join(A + "pdmx", x["mxl"].lstrip("./")), x["path"]))
    if isinstance(v, str): return out(v)
    r = B.pdmx(x, v)
    if isinstance(r, str): return out(r)
    T, bar, bars, lay = r; n = len(np.unique(T[:, 4])); base.update(players=n, bars=bars, notes=len(T), names=[p["name"] for p in v["parts"] if p["notes"] and not p["drums"]])
    if not 4 <= n <= 12: return out("not four to twelve players with notes")
    if abs(bar - round(bar)) > 1e-6: return out("a bar is not a whole number of quarter notes")
    if not 8 <= bars <= 300 or not 60 <= len(T) <= 12000: return out("too short or too long")
    best = None
    for l in lines:
        if l["kind"] == "b" and l["path"] == x["path"] or len(l["line"]) < 36: continue
        m = matchx.match(l["line"], T)
        if m is not None and (best is None or m[1]["fit"] > best[1]["fit"]): best = (m[0], m[1], l)
    if best is None: return out("the melody was not matched")
    y, info, l = best
    if info["fit"] < B.FIT: return out("poor fit")
    if (y == 1).sum() < B.MINMEL: return out("fewer than 20 melody notes")
    if info["known"] < B.MINKNOWN: return out("the key covers under 60% of the notes")
    if (y == 0).sum() < B.MINACC * (y >= 0).sum(): return out("almost no notes beside the melody")
    mel = np.where(y == 1)[0]; top = dbl = 0
    for i in mel:
        s = T[i, 0]; other = T[:, 4] != T[i, 4]; sounding = other & (T[:, 0] <= s + 1e-6) & (T[:, 0] + T[:, 1] > s + 1e-6)
        top += not (T[sounding, 2] > T[i, 2]).any(); dbl += bool((other & (np.abs(T[:, 0] - s) < 0.07) & ((T[:, 2] - T[i, 2]) % 12 == 0)).any())
    top /= len(mel); dbl /= len(mel); group = "a part above" if top < .7 else "doubled" if dbl >= .5 else "on top, alone" if top >= .9 and dbl < .3 else "mixed"
    return dict(base, T=T, y=y, bar=bar, fit=info["fit"], known=info["known"], melody=len(mel), top=top, doubled=dbl, group=group, main=int(collections.Counter(T[mel, 4].astype(int)).most_common(1)[0][0]))
if __name__ == "__main__":
    L = pickle.load(open(SC + "/lines.pkl", "rb")); rows = [x for x in json.load(open(A + "rows.json")) if x["tune"] not in MODERN]
    order = lambda V: sorted(V, key=lambda v: (-(v["incipit"] or 0), -v["agree"], v["path"]))[:B.MAXLINES]
    with Pool(3) as p: out = p.map(one, [(x, order(L[x["tune"]])) for x in rows], chunksize=4)
    def shape(o):
        T, y = o["T"], o["y"]; i = np.where(y == 1)[0][0]; return {(int(round((t - T[i, 0]) * 4)), int(p - T[i, 2])) for t, p in T[:, [0, 2]]}
    seen = collections.defaultdict(list)
    for o in sorted([o for o in out if "out" not in o], key=lambda o: (o["tune"], o["file"])):
        h = shape(o)
        if any(len(h & g) / len(h | g) >= .85 for g in seen[o["tune"]]): o["out"] = "a copy of another version"
        else: seen[o["tune"]].append(h)
    rng = np.random.default_rng(20261227); by = collections.defaultdict(list)
    for o in out:
        if "out" not in o: by[o["tune"]].append(o)
    for k, v in sorted(by.items()):
        for j in sorted(rng.permutation(len(v))[3:].tolist()): v[j]["out"] = "more than three versions of the tune"
    K = [o for o in out if "out" not in o]; pickle.dump(dict(kept=K, out=out), open(A + "pieces.pkl", "wb"))
    with open(A + "build.log", "w") as f:
        for o in out: print(o["tune"], "|", o.get("out") or f"KEPT {o['group']} top {o['top']:.2f} doubled {o['doubled']:.2f} players {o['players']} fit {o['fit']:.2f} {o['names']}", "|", o["title"][:60], "|", o["file"], file=f)
    print("candidates", len(out), collections.Counter(o.get("out", "kept") for o in out)); print("kept", len(K), "tunes", len(by), collections.Counter(o["group"] for o in K), collections.Counter(o["players"] for o in K))
