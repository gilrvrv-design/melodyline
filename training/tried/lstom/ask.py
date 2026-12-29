"""Every song's scores under every setting: ask.py <checked_hint folder> out.jsonl   (a second run goes on)

A line a song: its kind and work, F1 of melodyline alone, of each network alone (both readings), of each leaning, and
the share of the plain melody each reading marks. Nothing is chosen here (choose.py).
"""
import csv, json, os, sys
from multiprocessing import Pool
import numpy as np
from melodyline.carrier import carried
from melodyline.clues import note_clues
from melodyline.context import chances_around
from melodyline.finder import MISSING, SURE, _line, _trees
from melodyline.notes import Notes

STRENGTHS = {"R1": (2, 4), "R2": (2, 4), "R3": (0.5, 1)}
odds = lambda p: np.log(np.clip(p, SURE, 1 - SURE) / (1 - np.clip(p, SURE, 1 - SURE)))


def likeliest(start, p):
    """R2: at each start, the note the network finds likeliest."""
    top = {}
    for i, (s, c) in enumerate(zip(start, p)):
        if s not in top or c > p[top[s]]: top[s] = i
    m = np.zeros(len(p), bool); m[list(top.values())] = True; return m


def f1(got, truth):
    judged = truth >= 0; got = got & judged; mel = truth == 1
    return 2 * (got & mel).sum() / max(1, got.sum() + mel.sum())


def song(a):
    folder, row = a
    R = list(csv.DictReader(open(os.path.join(folder, "notes", row["file"] + ".csv"))))
    n, d = map(int, row["time_signature"].split("/")); q = d / 4
    part = [(float(r["start"]) * q, float(r["length"]) * q, int(r["pitch"]), int(r["loudness"])) for r in R]
    truth = np.array([int(r["melody"]) for r in R]); start = [r["start"] for r in R]
    notes = Notes.of([part], (n, d)); src = np.array([i for _, i in notes.source])
    first, second = _trees(); clues = note_clues(notes); clean = np.nan_to_num(clues, nan=MISSING)
    chance = second.chance(chances_around(notes, first.chance(clean)))
    def line(c):
        got = np.zeros(len(R), bool); got[[i for _, i in _line(notes, carried(notes, c, clues))]] = True; return got
    plain = line(chance); out = {"file": row["file"], "kind": row["kind"], "work": row["work"], "plain": f1(plain, truth)}
    for net in ("pop", "ours"):
        p = np.array([float(r["p_lstom_" + net]) for r in R]); marks = {"R1": p > 0.5, "R2": likeliest(start, p)}
        o = out[net] = {"alone": {k: f1(m, truth) for k, m in marks.items()}, "share": {k: float(m[plain].mean()) if plain.any() else 0.0 for k, m in marks.items()}}
        add = {"R1": marks["R1"].astype(float), "R2": marks["R2"].astype(float), "R3": odds(p)}
        for r, W in STRENGTHS.items():
            for w in W: o[f"{r} {w}"] = f1(line(1 / (1 + np.exp(-(odds(chance) + w * add[r][src])))), truth)
    return out


if __name__ == "__main__":
    folder, out = sys.argv[1], sys.argv[2]
    done = {json.loads(x)["file"] for x in open(out)} if os.path.exists(out) else set()
    rows = [r for r in csv.DictReader(open(os.path.join(folder, "songs.csv"))) if r["file"] not in done]
    with Pool(3) as p, open(out, "a") as f:
        for o in p.imap_unordered(song, [(folder, r) for r in rows]): f.write(json.dumps(o, default=float) + "\n"); f.flush()
