"""The exams' versions with three players or more, with the part's chance in the carrier step (W = 1)."""
import sys, csv, pickle, numpy as np
S = "/tmp/claude-0/s/910613016544/scratchpad"
sys.path[:0] = [S + "/part", S + "/over/mini", S + "/final"]
import final as X, mini, partsys as ps, try_ as T
from multiprocessing import Pool
F = X.F; M = None
def find(players, sig, w=1.0):
    global M
    if M is None: M = pickle.load(open(S + "/part/model.pkl", "rb"))
    notes = T.Notes.of(players, sig)
    if notes.alone.all(): return notes.source
    live = [k for k, q in enumerate(players) if q]; N = np.array([(*n, i) for i, k in enumerate(live) for n in players[k]], float); p = N[:, 4].astype(int)
    start = np.cumsum([0] + [len(players[k]) for k in live]); row = np.array([start[live.index(a)] + i for a, i in notes.source])
    n = N.copy(); n[:, 0] -= min(n[:, 0].min(), 0); bar = float(sig[0]); W, w_, c = ps.feats(n[:, :4], p, len(live), bar); P = np.clip(ps.chance(M["bar"], w_), 1e-3, 1 - 1e-3)
    pb = np.maximum((n[:, 0] / bar + 1e-6).astype(int), 0); extra = np.log(P / (1 - P))[p, pb][row]
    first, second = F._trees(); clues = F.note_clues(notes); clean = np.nan_to_num(clues, nan=F.MISSING); chance = second.chance(F.chances_around(notes, first.chance(clean)))
    return [notes.source[i] for i in sorted({*T.best_line(notes, T.carried(notes, chance, clues, extra, w)), *np.flatnonzero(notes.alone).tolist()})]
def one(r):
    F.find_melody = find
    out = (X.version if r["exam"] == "first" else mini.version)((f"{S}/{'final' if r['exam']=='first' else 'over/mini'}/v/{r['piece']}__{r['file']}.mid", ["now"]))
    return r["exam"], r["piece"], r["file"], int(r["players"]), float(r["melodyline_f1"]), (100 * out[4][0] if len(out) > 2 else None)
if __name__ == "__main__":
    rows = [r for r in csv.DictReader(open("/home/user/melodyline/benchmark/versions.csv")) if r["exam"] in ("first", "second") and int(r["players"]) >= 3]
    with Pool(3) as pool: R = pool.map(one, rows, chunksize=1)
    pickle.dump(R, open(S + "/part/bench.pkl", "wb")); R = [r for r in R if r[5] is not None]; rng = np.random.default_rng(0)
    for name, v in (("3-4 players", [r for r in R if r[3] <= 4]), ("5+ players", [r for r in R if r[3] > 4]), ("all", R)):
        a = np.array([r[4] for r in v]); b = np.array([r[5] for r in v]); d = b - a; pc = np.array([r[1] for r in v]); u = np.unique(pc)
        bs = [np.concatenate([d[pc == s] for s in rng.choice(u, len(u))]).mean() for _ in range(2000)]
        print(f"{name:12}{len(v):4}  1.3.0 {a.mean():.2f}  with part chance {b.mean():.2f}  change {d.mean():+.2f} ({np.percentile(bs,2.5):+.2f} to {np.percentile(bs,97.5):+.2f})  better {int((d>1).sum())} worse {int((d<-1).sum())}")
    for r in sorted(R, key=lambda r: r[5] - r[4])[:5] + sorted(R, key=lambda r: r[4] - r[5])[:5]: print(f"   {r[2][:46]:46} {r[3]:2} parts {r[4]:5.1f} -> {r[5]:5.1f}")
