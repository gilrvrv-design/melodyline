"""Scores the classical themes test again, from the answers beside it.

    python score_classical.py <repository> <lmd_full folder> [first n files] [out.csv]

Needs the repository, NumPy and mido. The MIDI files are other people's work and are not
here; each is named by its MD5 sum, which is its name in lmd_full. It prints the mean F1 of
melodyline and of the highest note and says how many files differ from classical_scores.csv.
"""

import csv
import gzip
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NEAR = 0.13  # quarter notes: how far an onset may be from the theme's


def midi(folder, md5):
    for q in (f"{folder}/{md5[0]}/{md5}.mid", f"{folder}/{md5}.mid"):
        if os.path.exists(q):
            return q


def judge(times, pitches, places):
    """The theme's notes that were found, and which notes of the file lie in a judged place
    without belonging to the theme."""
    key, inside, right = [], np.zeros(len(times), bool), np.zeros(len(times), bool)
    for p in places:
        inside |= (times >= p["times"][0] - NEAR) & (times <= p["times"][-1] + NEAR)
        key += [(t, c) for t, c, f in zip(p["times"], p["pitch_classes"], p["found"]) if f]
    for t, c in key:
        right |= (np.abs(times - t) < NEAR) & (pitches % 12 == c)
    return key, inside & ~right


def f1(chosen, times, pitches, key, wrong):
    hit, extra = set(), 0
    for i in chosen:
        found = [
            j for j, (t, c) in enumerate(key) if abs(t - times[i]) < NEAR and c == pitches[i] % 12
        ]
        hit.update(found)
        extra += not found and bool(wrong[i])
    return 200 * len(hit) / (len(key) + len(hit) + extra)


def one(job):
    """Mean F1 of melodyline and of the highest note on one file, or None if it is missing."""
    repo, folder, md5, themes = job
    for q in (repo + "/src", repo + "/training/sources", repo + "/training"):
        if q not in sys.path:
            sys.path.insert(0, q)
    os.environ.setdefault("MELODYLINE_WORK", folder)  # training/work.py asks for it; not used
    from match import notes
    from melodyline import find_melody

    path = midi(folder, md5)
    if path is None:
        return None
    players, sig = notes(path)
    parts = [sorted(v) for v in players.values() if len(v)]
    flat = [(p, i) for p, part in enumerate(parts) for i in range(len(part))]
    where = {x: k for k, x in enumerate(flat)}
    times = np.array([parts[p][i][0] for p, i in flat], float)
    pitches = np.array([parts[p][i][2] for p, i in flat], int)
    key, wrong = judge(times, pitches, [q for t in themes for q in t["places"]])
    u = 4 / sig[1]  # find_melody counts in beats of the time signature
    beats = [[(s / u, d / u, p, v) for s, d, p, v in part] for part in parts]
    top = {}
    for k in range(len(times)):
        g = round(times[k] * 24)
        if g not in top or pitches[top[g]] < pitches[k]:
            top[g] = k
    ours = [where[tuple(x)] for x in find_melody(beats, sig)]
    return [md5] + [round(f1(c, times, pitches, key, wrong), 2) for c in (ours, list(top.values()))]


def main(repo, folder, first=None, out=None):
    answers = json.load(gzip.open(HERE + "/../classical_answers.json.gz", "rt"))
    with open(HERE + "/../classical_scores.csv", encoding="utf8") as f:
        listed = {r["lakh_md5"]: r for r in csv.DictReader(f)}
    jobs = [(repo, folder, k, answers[k]) for k in sorted(answers)][: int(first) if first else None]
    with Pool(max(1, min(6, (os.cpu_count() or 2) - 2))) as pool:
        done = pool.map(one, jobs, chunksize=2)
    rows = [r for r in done if r]
    if not rows:
        sys.exit("none of the files was found in " + folder)
    a = np.array([r[1:] for r in rows])
    b = np.array([[float(listed[r[0]][k]) for k in ("melodyline", "highest_note")] for r in rows])
    print(f"{len(rows)} files, {len(jobs) - len(rows)} not found")
    for k, name in enumerate(("melodyline", "highest note")):
        differ = int((np.abs(a[:, k] - b[:, k]) > 0.011).sum())
        print(
            f"  {name:14}{a[:, k].mean():7.2f}   listed {b[:, k].mean():7.2f}"
            f"   files that differ: {differ}"
        )
    if out:
        with open(out, "w", newline="") as f:
            csv.writer(f).writerows([["lakh_md5", "melodyline", "highest_note"], *rows])


if __name__ == "__main__":
    main(*sys.argv[1:])
