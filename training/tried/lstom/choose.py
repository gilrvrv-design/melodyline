"""Choosing and the test: choose.py asked.jsonl choose|test [net] [setting]   (setting as 'R3 1 0.2', the last the check)"""
import hashlib, json, sys
import numpy as np

KINDS = ("pop_piano", "known_tunes", "classical_themes", "hymns")
side = lambda o: "choose" if hashlib.sha1(o["work"].encode()).digest()[0] % 2 == 0 else "test"
def score(o, net, r, w, s):
    """A song's F1 under a setting: the leaning if the check passes, melodyline alone if not."""
    return o[net][f"{r} {w}"] if o[net]["share"]["R1" if r == "R1" else "R2"] >= s else o["plain"]
def boot(d):
    r = np.random.default_rng(0); d = np.asarray(d); return np.percentile(d[r.integers(0, len(d), (10000, len(d)))].mean(1), [2.5, 97.5])
SETTINGS = [(r, w, s) for r, W in (("R1", (2, 4)), ("R2", (2, 4)), ("R3", (0.5, 1))) for w in W for s in (0, 0.2, 0.5)]

if __name__ == "__main__":
    A = [json.loads(x) for x in open(sys.argv[1])]; which = sys.argv[2]; net = sys.argv[3] if len(sys.argv) > 3 else "pop"
    K = {k: [o for o in A if o["kind"] == k and side(o) == which] for k in KINDS}
    mean = lambda f: [100 * np.mean([f(o) for o in K[k]]) for k in KINDS]
    print(f"{which}, network {net}: " + ", ".join(f"{k} {len(K[k])} files of {len({o['work'] for o in K[k]})} works" for k in KINDS))
    plain = mean(lambda o: o["plain"]); row = lambda name, v: print(f"{name:22}" + "".join(f"{x:8.2f}" for x in v))
    row("melodyline alone", plain)
    if which == "choose":
        best = None
        for r, w, s in SETTINGS:
            v = mean(lambda o: score(o, net, r, w, s)); ok = all(x >= p for x, p in zip(v[1:], plain[1:]))
            row(f"{r} {w} check {s}" + ("" if ok else " x"), v)
            if ok and v[0] > plain[0] and (best is None or v[0] > best[0]): best = (v[0], r, w, s)
        print("chosen:", best)
    else:
        r, w, s = sys.argv[4].split(); w = float(w) if "." in w else int(w); s = float(s)
        for m in ("R1", "R2"): row(f"network alone {m}", mean(lambda o: o[net]["alone"][m]))
        row("always leaning", mean(lambda o: o[net][f"{r} {w}"])); row(f"{r} {w} check {s}", mean(lambda o: score(o, net, r, w, s)))
        for k in KINDS:
            d = 100 * np.array([score(o, net, r, w, s) - o["plain"] for o in K[k]]); lo, hi = boot(d)
            print(f"  {k:18} change {d.mean():+6.2f} ({lo:+.2f} to {hi:+.2f})  better {(d > 0.05).sum()}  worse {(d < -0.05).sum()}  hint used {sum(o[net]['share']['R1' if r == 'R1' else 'R2'] >= s for o in K[k])} of {len(d)}")
