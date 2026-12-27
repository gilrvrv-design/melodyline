"""The eleven versions whose names versions.csv cuts short, then the figures for all 110."""
import sys, csv, glob, pickle, numpy as np
S = "/tmp/claude-0/s/910613016544/scratchpad"; sys.path.insert(0, S + "/part")
import bench as B
def one(r):
    B.F.find_melody = B.find; d = f"{S}/{'final' if r[0]=='first' else 'over/mini'}/v/"; q = glob.glob(glob.escape(d + f"{r[1]}__{r[2]}") + "*.mid"); assert len(q) == 1, q
    out = (B.X.version if r[0] == "first" else B.mini.version)((q[0], ["now"])); return (*r[:5], 100 * out[4][0] if len(out) > 2 else None)
if __name__ == "__main__":
    R = pickle.load(open(S + "/part/bench.pkl", "rb"))
    with B.Pool(3) as pool: new = pool.map(one, [r for r in R if r[5] is None], chunksize=1)
    for r in new: print(f"   {r[2][:44]:44} {r[3]:2} parts {r[4]:5.1f} -> {r[5]:5.1f}")
    R = [r for r in R if r[5] is not None] + new; pickle.dump(R, open(S + "/part/bench110.pkl", "wb")); rng = np.random.default_rng(0)
    for name, v in (("3-4 players", [r for r in R if r[3] <= 4]), ("5+ players", [r for r in R if r[3] > 4]), ("all", R)):
        a = np.array([r[4] for r in v]); b = np.array([r[5] for r in v]); d = b - a; pc = np.array([r[1] for r in v]); u = np.unique(pc)
        bs = [np.concatenate([d[pc == s] for s in rng.choice(u, len(u))]).mean() for _ in range(2000)]
        print(f"{name:12}{len(v):4}  1.3.0 {a.mean():.2f}  with part chance {b.mean():.2f}  change {d.mean():+.2f} ({np.percentile(bs,2.5):+.2f} to {np.percentile(bs,97.5):+.2f})  better {int((d>1).sum())} worse {int((d<-1).sum())}")
