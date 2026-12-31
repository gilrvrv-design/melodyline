"""The control, the placebo and the techniques, each learned on one half and scored on the other, both ways:
fit.py <folder of prep.py's songs> out.json"""
import glob, hashlib, json, sys
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from melodyline.carrier import carried
from melodyline.finder import SURE, _line
from melodyline.notes import Notes

NEW = {"T1 key": range(0, 5), "T2 their six": range(5, 11), "T3 song-wide": range(11, 16), "T5 all three": range(0, 16)}
odds = lambda p: np.log(np.clip(p, SURE, 1 - SURE) / (1 - np.clip(p, SURE, 1 - SURE)))


def read(path):
    z = np.load(path); P = z["players"]; players = [[tuple(r[1:]) for r in P if r[0] == i] for i in range(int(P[:, 0].max()) + 1)]
    return dict(kind=str(z["kind"]), work=str(z["work"]), notes=Notes.of([[(s, d, int(p), int(v)) for s, d, p, v in pl] for pl in players], tuple(int(x) for x in z["sig"])),
                clues=z["clues"], chance=z["chance"], truth=z["truth"], base=np.column_stack([odds(z["chance"]), odds(z["initial"]), np.nan_to_num(z["clues"], nan=-99.0)]), new=z["new"])


def f1(song, chance):
    got = np.zeros(len(song["truth"]), bool); src = {s: i for i, s in enumerate(song["notes"].source)}
    got[[src[s] for s in _line(song["notes"], carried(song["notes"], chance, song["clues"]))]] = True
    y = song["truth"]; got &= y >= 0; return 2 * (got & (y == 1)).sum() / max(1, got.sum() + (y == 1).sum())


def columns(song, name, rng):
    if name == "placebo": return np.column_stack([song["base"], rng.normal(size=(len(song["truth"]), 2))])
    return np.column_stack([song["base"], song["new"][:, list(NEW[name])]]) if name in NEW else song["base"]


if __name__ == "__main__":
    S = [read(p) for p in sorted(glob.glob(sys.argv[1] + "/*.npz"))]
    half = [hashlib.sha1(s["work"].encode()).digest()[0] % 2 for s in S]; out = [dict(kind=s["kind"], work=s["work"], alone=f1(s, s["chance"])) for s in S]
    for name in ("control", "placebo", *NEW, "T4 focal weights"):
        for h in (0, 1):
            rng = np.random.default_rng(h); L = [s for s, x in zip(S, half) if x == h]; X = np.vstack([columns(s, name, rng) for s in L]); y = np.concatenate([s["truth"] for s in L]); ok = y >= 0
            w = None
            if name.startswith("T4"):
                c = np.clip(np.concatenate([s["chance"] for s in L]), SURE, 1 - SURE); w = (np.where(y == 1, 0.75 * (1 - c) ** 2, 0.25 * c**2) + 1e-4)[ok]
            m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=1.0, early_stopping=False, random_state=0).fit(X[ok], y[ok], sample_weight=w)
            for s, x, o in zip(S, half, out):
                if x != h: o[name] = f1(s, m.predict_proba(columns(s, name, rng))[:, 1])
        print(name, {k: round(100 * np.mean([o[name] for o in out if o["kind"] == k]), 2) for k in sorted({o["kind"] for o in out})}, flush=True)
    json.dump(out, open(sys.argv[2], "w"), default=float)
