"""The detector of GATE_RULES.md.
gate.py facts <pop training folder> <0|1|all> <one-part folder> out.jsonl   a model taught on half 0 or 1 of the pop songs judges the other half; on all, the one-part songs
gate.py test half0.jsonl half1.jsonl all.jsonl                              the detectors learned and the test"""
import glob, hashlib, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from melodyline.carrier import carried
from melodyline.context import chances_around
from melodyline.finder import _line, _trees

OWN = ("A848 sure", "A848 marks", "A848 along its line", "1.3.0 sure", "1.3.0 along its line", "marked share of 1.3.0's line", "the lines' F1")
NOTES = ("notes a beat", "sounding at a start", "pitch range", "median pitch", "under middle C", "starts of several notes", "median length")


def facts(s, p, chance):
    """A file's facts for the detectors, and each model's F1."""
    n = s["notes"]; y = s["truth"]; src = {x: i for i, x in enumerate(n.source)}
    def line(c):
        got = np.zeros(len(y), bool); got[[src[x] for x in _line(n, carried(n, c, s["raw"]))]] = True; return got
    f1 = lambda a, b: 2 * (a & b).sum() / max(1, a.sum() + b.sum())
    a, b = line(p), line(chance); judged = y >= 0; start = np.round(n.start * 8) / 8; _, first, count = np.unique(start, return_index=True, return_counts=True)
    sounding = np.array([((n.start <= t) & (n.end > t)).sum() for t in n.start[:: max(1, len(y) // 400)]])
    return {"own": [np.abs(2 * p - 1).mean(), (p > 0.5).mean(), p[a].mean(), np.abs(2 * chance - 1).mean(), chance[b].mean(), (p[b] > 0.5).mean(), f1(a, b)],
            "notes": [len(y) / max(1.0, n.end.max() - n.start.min()), sounding.mean(), np.percentile(n.pitch, 95) - np.percentile(n.pitch, 5), np.median(n.pitch), (n.pitch < 60).mean(), (count > 1).mean(), np.median(n.dur)],
            "A848": f1(a & judged, y == 1), "1.3.0": f1(b & judged, y == 1)}


def boot(d):
    r = np.random.default_rng(0); d = np.asarray(d); return np.percentile(d[r.integers(0, len(d), (10000, len(d)))].mean(1), [2.5, 97.5])


if __name__ == "__main__" and sys.argv[1] == "facts":
    from fit import around, read, taught
    pop = [read(p) for p in sorted(glob.glob(sys.argv[2] + "/*.npz"))]; which = sys.argv[3]
    learn, judge = (pop, []) if which == "all" else (pop[int(which)::2], pop[1 - int(which)::2])
    if which == "all": del pop
    first, second = taught(learn); mine = lambda s: second.predict_proba(around(s, first.predict_proba(s["clues"])[:, 1]))[:, 1]
    with open(sys.argv[5], "w") as f:
        for s in judge:  # 1.3.0's chance here is worked out anew: the pop songs were prepared with their clues only
            t1, t2 = _trees(); chance = t2.chance(chances_around(s["notes"], t1.chance(s["clues"])))
            f.write(json.dumps({"file": s["name"], "kind": "pop_piano", "work": "learning", **facts(s, mine(s), chance)}, default=float) + "\n"); f.flush()
        for path in sorted(glob.glob(sys.argv[4] + "/*.npz")) if which == "all" else []:
            s = read(path); z = np.load(path)
            f.write(json.dumps({"file": s["name"], "kind": s["kind"], "work": str(z["work"]), **facts(s, mine(s), z["chance"])}, default=float) + "\n"); f.flush()

if __name__ == "__main__" and sys.argv[1] == "test":
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    read_all = lambda q: [json.loads(x) for x in open(q)]; side = lambda o: "choose" if hashlib.sha1(o["work"].encode()).digest()[0] % 2 == 0 else "test"
    A = read_all(sys.argv[4]); L = read_all(sys.argv[2]) + read_all(sys.argv[3]) + [o for o in A if o["kind"] != "pop_piano" and side(o) == "choose"]; T = [o for o in A if side(o) == "test"]
    D = {"D1 which is better": (lambda o: o["own"] + o["notes"], lambda o: o["A848"] > o["1.3.0"]), "D2 what kind": (lambda o: o["notes"], lambda o: o["kind"] == "pop_piano")}
    kinds = ("pop_piano", "known_tunes", "classical_themes", "hymns"); K = {k: [o for o in T if o["kind"] == k] for k in kinds}
    print(f"learned from {len(L)} files; test: " + ", ".join(f"{k} {len(K[k])}" for k in kinds))
    row = lambda name, f: print(f"{name:26}" + "".join(f"{100 * np.mean([f(o) for o in K[k]]):9.2f}" for k in kinds))
    row("1.3.0 alone", lambda o: o["1.3.0"]); row("A848 alone", lambda o: o["A848"]); row("the better, file by file", lambda o: max(o["A848"], o["1.3.0"]))
    for name, (x, y) in D.items():
        m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000)).fit([x(o) for o in L], [y(o) for o in L])
        for o in T: o[name] = m.predict_proba([x(o)])[0, 1] >= 0.5
        row(name, lambda o: o["A848"] if o[name] else o["1.3.0"])
        for k in kinds:
            d = 100 * np.array([(o["A848"] if o[name] else o["1.3.0"]) - o["1.3.0"] for o in K[k]]); lo, hi = boot(d)
            print(f"    {k:18} change {d.mean():+6.2f} ({lo:+.2f} to {hi:+.2f})  to A848: {sum(o[name] for o in K[k])} of {len(d)}  better {(d > 0.05).sum()}  worse {(d < -0.05).sum()}")
        if name.startswith("D1"): print("    weights:", dict(zip(OWN + NOTES, np.round(m[-1].coef_[0], 2))))
