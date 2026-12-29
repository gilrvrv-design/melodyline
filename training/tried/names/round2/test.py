"""The test, once: the test songs (told by words, kept out of everything), then the benchmark, the hint read from each
file's names by the library. test.py parts.pkl lakh.pkl out.pkl   (from $MELODYLINE_WORK/final; lakh.pkl's paths from m101)"""
import os, sys, glob, pickle, numpy as np, mido
W = os.environ["MELODYLINE_WORK"]; HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [W + "/final", W + "/over/mini", HERE, os.path.join(HERE, "..", "..", "sources")]
from multiprocessing import Pool
import final as X, mini as M
from match import notes
from fit import group
from melodyline.finder import find_led
from melodyline.names import Part, named_player
def lead_of(q, keys, sizes):
    """The player the file's names say leads, among ``keys`` (track, channel), by the library's rule."""
    called = {}
    for i, t in enumerate(mido.MidiFile(q, clip=True).tracks):
        for x in t:
            if x.type == "track_name": called.setdefault(i, x.name)
    return named_player([Part(t, c, called.get(t, ""), n) for (t, c), n in zip(keys, sizes)])
def song(a):
    """A test song: F1 in the bars where the singer sings, without the hint and with the library's."""
    q, sung = a
    try: tc, sig = notes(q)
    except Exception: return None
    ks = sorted(tc, key=lambda k: -len(tc[k]))[:15]
    if sum(map(len, tc.values())) > 12000: return None
    bar = sig[0] * 4 / sig[1]; players = [tc[k] for k in ks]; K = lambda L: {(round(s * 8), p % 12) for s, d, p, v in L}
    truth = K([x for k in ks if k in sung for x in tc[k]]); bars = {int(s / 8 / bar) for s, _ in truth}
    f1 = lambda G: (lambda G: 2 * len(G & truth) / max(1, len(G) + len(truth)))({k for k in G if int(k[0] / 8 / bar) in bars})
    lead = lead_of(q, ks, [len(p) for p in players]); plain = find_led(players, sig); led = find_led(players, sig, lead)
    of = lambda r: f1(K([players[a][i] for a, i in r.melody]))
    return q, lead is not None, led.used, (ks[lead] in sung) if lead is not None else None, of(plain), of(led)
LEAD = {}; _read = X.read
def read(q):
    ks, T, P, pos, sig = _read(q); LEAD["i"] = lead_of(q, ks, [len(p) for p in P]); return ks, T, P, pos, sig
def picks(ts, T, P, pos, sig):
    X.use("now"); plain = find_led(P, sig); led = find_led(P, sig, LEAD["i"])
    LEAD["used"] = led.used
    return [[pos[p][i] for p, i in plain.melody], [pos[p][i] for p, i in led.melody], X.highest(T)]
X.read = read; X.picks = picks
def boot(d):
    d = np.asarray(d); r = np.random.default_rng(0); m = d[r.integers(0, len(d), (10000, len(d)))].mean(1); return np.percentile(m, [2.5, 97.5])
def table(name, R):
    v = np.array([(r[4] if len(r) > 4 else r[3])[:3] for r in R]); d = 100 * (v[:, 1] - v[:, 0]); lo, hi = boot(d)
    print(f"{name:34}{len(R):4}  1.3.0 {100 * v[:, 0].mean():6.2f}  with the names {100 * v[:, 1].mean():6.2f}  change {d.mean():+.2f} ({lo:+.2f} to {hi:+.2f})  files changed {(np.abs(d) > 1e-9).sum()}", flush=True)
if __name__ == "__main__":
    O = pickle.load(open(sys.argv[1], "rb")); R = pickle.load(open(sys.argv[2], "rb")); here = os.getcwd()
    J = [(q, {tuple(x) for x in R[q][2]}) for q, _ in O if group(q) == "test"]
    os.chdir(W + "/m101")
    with Pool(3) as p: T = [o for o in p.map(song, J, chunksize=2) if o]
    os.chdir(here)
    v = np.array([(o[4], o[5]) for o in T]); n = np.array([o[1] for o in T]); u = np.array([o[2] for o in T]); d = 100 * (v[:, 1] - v[:, 0])
    print(f"Test songs {len(T)}: named {n.sum()}, hint used {u.sum()}, the name is the singer in {sum(bool(o[3]) for o in T if o[1])}", flush=True)
    for name, k in (("all", n | ~n), ("with a named part", n), ("without", ~n)):
        lo, hi = boot(d[k]) if k.any() else (0, 0)
        print(f"  {name:20}{k.sum():4}  1.3.0 {100 * v[k, 0].mean():6.2f}  with the names {100 * v[k, 1].mean():6.2f}  change {d[k].mean():+.2f} ({lo:+.2f} to {hi:+.2f})", flush=True)
    B = pickle.load(open(W + "/final/bands.pkl", "rb"))
    with Pool(3) as p:
        R1 = p.map(X.version, [(q, ["now"]) for q in sorted(glob.glob(W + "/final/v/*.mid"))], chunksize=1)
        RB = p.map(X.band, [(b[0], b[1], b[2], ["now"]) for b in B], chunksize=1)
        R2 = p.map(M.version, [(q, ["now"]) for q in sorted(glob.glob(W + "/over/mini/v/*.mid")) if M.SRC.get(os.path.basename(q).split("__")[0])], chunksize=1)
    pickle.dump((T, R1, RB, R2), open(sys.argv[3], "wb"))
    def once(R):
        """The versions scored, each once."""
        seen = set(); return [r for r in R if len(r) > 2 and not (r[5] in seen or seen.add(r[5]))]
    table("First set", once(R1)); table("Second set", once(R2))
    for how in ("words", "name"): table("Band songs told by " + how, [r for r in RB if len(r) > 2 and r[2] == how])
