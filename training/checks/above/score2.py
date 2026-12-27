"""score.py with the two exams' rule (final.judge): a picked note at a melody note's time and pitch class is a hit whoever plays it; a picked note keyed "not melody" is an extra; unjudged picks elsewhere count for nothing."""
import sys, pickle, collections, numpy as np
sys.path.insert(0, sys.argv[1]); from melodyline import find_melody
from multiprocessing import Pool
A = "/tmp/claude-0/s/910613016544/scratchpad/above/"
def one(o):
    N, y = o["T"], o["y"]; cs = np.unique(N[:, 4]); ix = [np.where(N[:, 4] == c)[0] for c in cs]
    got = [ix[p][i] for p, i in find_melody([[(N[j, 0], N[j, 1], int(N[j, 2]), int(N[j, 3])) for j in q] for q in ix], (int(round(o["bar"])), 4))]
    hi = {}
    for i in range(len(N)):
        g = round(N[i, 0] * 12)
        if g not in hi or N[hi[g], 2] < N[i, 2]: hi[g] = i
    key = [(N[i, 0], int(N[i, 2]) % 12) for i in np.where(y == 1)[0]]
    def judge(sel):
        hit = set(); ex = 0
        for i in sel:
            h = [j for j, (a, p) in enumerate(key) if abs(a - N[i, 0]) < .13 and p == int(N[i, 2]) % 12]
            if h: hit.update(h)
            elif y[i] == 0: ex += 1
        return 2 * len(hit) / (len(key) + len(hit) + ex)
    took = collections.Counter(N[got, 4].astype(int)); follow = took.most_common(1)[0]; nm = lambda k: o["names"][k] if k < len(o["names"]) else "?"
    octave = float(np.mean([N[i, 2] for i in got]) - np.mean(N[y == 1, 2]))
    return dict(tune=o["tune"], file=o["file"], title=o["title"], group=o["group"], players=o["players"], top=o["top"], doubled=o["doubled"], ml=judge(got), high=judge(list(hi.values())), main=nm(o["main"]), followed=nm(follow[0]), followed_share=follow[1] / len(got), names=o["names"], higher=octave)
if __name__ == "__main__":
    K = pickle.load(open(A + "pieces.pkl", "rb"))["kept"]
    with Pool(3) as p: R = p.map(one, K, chunksize=1)
    pickle.dump(R, open(A + "scores2.pkl", "wb"))
    for g in ("on top, alone", "mixed", "doubled", "a part above", None):
        v = [r for r in R if g in (None, r["group"])]
        print(f"{g or 'all':14} {len(v):3} pieces {len({r['tune'] for r in v}):3} tunes  1.3.0 {100*np.mean([r['ml'] for r in v]):5.1f}  highest note {100*np.mean([r['high'] for r in v]):5.1f}  under 50%: {sum(r['ml']<.5 for r in v)}  under 80%: {sum(r['ml']<.8 for r in v)}")
    for r in sorted(R, key=lambda r: r["ml"])[:18]: print(f"  {100*r['ml']:5.1f} high {100*r['high']:5.1f} {r['group']:13} {r['players']:2}p top {r['top']:.2f} dbl {r['doubled']:.2f} melody in '{r['main'][:14]}' followed '{r['followed'][:14]}' {r['followed_share']:.0%} picks {r['higher']:+.0f} st | {r['title'][:34]} | {r['names']}")
