"""A848's chance as a hint to 1.3.0, every song under every setting, as lstom/ask.py does for LStoM:
boost.py <pop training folder> <one-part folder of lstom/techniques/prep.py> out.jsonl      then lstom/choose.py out.jsonl choose|test a848 [setting]"""
import glob, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "lstom")]
from ask import STRENGTHS, f1, likeliest, odds
from fit import around, read, taught
from melodyline.carrier import carried
from melodyline.finder import _line

if __name__ == "__main__":
    pop = [read(p) for p in sorted(glob.glob(sys.argv[1] + "/*.npz"))]; first, second = taught(pop); del pop
    with open(sys.argv[3], "w") as f:
        for path in sorted(glob.glob(sys.argv[2] + "/*.npz")):
            s = read(path); z = np.load(path); chance = z["chance"]; truth = s["truth"]; src = {x: i for i, x in enumerate(s["notes"].source)}
            def line(c):
                got = np.zeros(len(truth), bool); got[[src[x] for x in _line(s["notes"], carried(s["notes"], c, s["raw"]))]] = True; return got
            p = second.predict_proba(around(s, first.predict_proba(s["clues"])[:, 1]))[:, 1]; plain = line(chance)
            marks = {"R1": p > 0.5, "R2": likeliest(np.round(s["notes"].start, 4).tolist(), p)}; add = {"R1": marks["R1"].astype(float), "R2": marks["R2"].astype(float), "R3": odds(p)}
            o = {"alone": {k: f1(m, truth) for k, m in marks.items()}, "own line": f1(line(p), truth), "share": {k: float(m[plain].mean()) if plain.any() else 0.0 for k, m in marks.items()}}
            for r, W in STRENGTHS.items():
                for w in W: o[f"{r} {w}"] = f1(line(1 / (1 + np.exp(-(odds(chance) + w * add[r])))), truth)
            f.write(json.dumps({"file": s["name"], "kind": s["kind"], "work": str(z["work"]), "plain": f1(plain, truth), "a848": o}, default=float) + "\n"); f.flush()
