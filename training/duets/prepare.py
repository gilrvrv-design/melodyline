"""Rebuild only manifest entries. Run with the training data paths documented in README."""

import csv, os, pickle, re, sys
from pathlib import Path
from functools import cache
import music21
import numpy as np
import work, base, clas, synth, twos, build8 as v
import melodyline.finder as F
from melodyline.trees import Trees

v.feats2 = lambda *args: None
here = Path(__file__).resolve().parent
data = Path(work.WORK)


@cache
def duet_tree():
    with np.load(Path(work.DUET) / "src/duet/orchestrator/melody/trees.npz") as a:
        return Trees.kept(a, "first"), Trees.kept(a, "second")


def inputs(n):
    x = np.nan_to_num(F.note_clues(n), nan=F.MISSING)

    def run(pair):
        a, b = pair
        p = a.chance(x)
        z = F.chances_around(n, p)
        return p, b.chance(z)

    p, q = run(F._trees())
    a, b = run(duet_tree())
    return np.column_stack((p, q, a, b, x)).astype(np.float32)


def synthetic(i, r):
    b = int(r.choice([3, 4, 4, 4, 6]))
    bars = int(r.choice([3, 4, 5, 6, 8, 10, 12, 16, 20, 24]))
    # Reuse small motives with diatonic variations in a randomly placed register.
    scale = r.choice([[0, 2, 4, 5, 7, 9, 11], [0, 2, 3, 5, 7, 8, 10]])
    key = r.integers(48, 75)

    def pitch(x):
        return int(key + scale[x % 7] + 12 * (x // 7))

    motif = []
    pos = 0
    for k in range(int(r.integers(4, 16))):
        pos = int(
            np.clip(pos + r.choice([-4, -3, -2, -1, -1, -1, 0, 0, 0, 1, 1, 1, 2, 3, 4]), -4, 6)
        )
        motif.append(pos)
    unit = float(r.choice([0.5, 1, 1, 1, 1.5, 2]))
    same = r.random() < 0.35
    step = float(r.choice([1, 2, b / 2, b, b * 2]))
    pattern = r.choice(["chord", "chord", "held", "bass", "arp", "pulse", "broken", "parallel"])
    bass = int(r.choice([-14, -10, -9, -8, -7, -7, -6, -5, -4, -2, 3]))
    span = float(r.choice([b / 2, b, b * 2, b * 4, bars * b, bars * b]))
    changes = r.random() < 0.38
    solo = r.random() < 0.22
    octave = int(r.choice([0, 0, 0, 12, -12]))
    vel = int(r.integers(48, 104))
    uniform = r.random() < 0.6
    leg = float(r.uniform(0.62, 1))

    def note(t, d, p, part, ismel):
        v = (
            vel
            if uniform
            else int(np.clip(vel + r.integers(-16, 17) + (5 if ismel else 0), 30, 126))
        )
        return (t, d, p, v, part, ismel)

    def lead(t):
        return int(t // span) % 2

    T = []
    t = float(r.choice([0, 0, 0, 0, 0.5, 1, 2]))
    j = 0
    while t < b * bars:
        d = unit if same else float(r.choice([0.5, 0.5, 1, 1, 1, 1, 1.5, 2]))
        d = min(d, b * bars - t)
        k = motif[j % len(motif)] + int(r.choice([-1, 0, 0, 0, 1])) * (j >= len(motif))
        p = lead(t)
        if changes and r.random() < 0.17:
            p = 1 - p
        T.append(note(t, d * leg, pitch(k) + octave * p, p, 1))
        j += 1
        t += d
        if not same and r.random() < 0.05:
            t += 0.5
    A = []
    repeat = r.random() < 0.32
    for k, t in enumerate(np.arange(0, b * bars, step)):
        if r.random() < 0.07:
            continue
        root = bass + (0 if repeat else int(r.choice([-3, -2, 0, 0, 1, 3])))
        owner = 1 - lead(t)
        if pattern == "parallel":
            A = [note(t, d, p - 3 - int(r.integers(0, 2)), 1 - z, 0) for t, d, p, v, z, label in T]
            break
        if pattern in ("arp", "broken"):
            for u, offset in enumerate([0, 2, 4, 2]):
                A.append(note(t + u * step / 4, step * 0.22, pitch(root + offset), owner, 0))
        else:
            width = 3 if pattern == "chord" else (int(r.integers(1, 5)) if pattern == "held" else 1)
            for u in range(width):
                A.append(note(t, step * r.uniform(0.65, 1.0), pitch(root + 2 * u), owner, 0))
    if solo:
        # Alternate with isolated responses or unison fragments.
        for t, d, p, v, z, _ in T:
            if r.random() < 0.21:
                A.append(note(t, d, p + int(r.choice([-12, 0, 12])), 1 - z, 0))
    return np.array(T + A, float), b


def pop(i, r):
    p = base.PRACT[i]
    T = base.read(p)
    N, y = base.two(T)
    a = max(0, float(r.integers(0, 10)) * 4)
    ix = (N[:, 0] >= a) & (N[:, 0] < a + r.choice([20, 28, 40, 56, 72]))
    N = N[ix].copy()
    y = y[ix]
    N[:, 0] -= a
    N[:, 2] += r.integers(-6, 6)
    if r.random() < 0.5:
        N[:, 3] = 80
    if r.random() < 0.7:
        N = base.share(N, str(r.choice(["bar", "half", "phrase"])), r)
    return np.c_[N, y], 4


def arrange(T, r):
    b = int(r.choice([3, 4, 4, 4, 6]))
    T = T[: int(r.integers(21, 90))].copy()
    T[:, 0] -= T[0, 0]
    if np.median(T[:, 1]) < 0.4:
        T[:, :2] *= 2
    T[:, 2] += r.integers(56, 73) - round(np.mean(T[:, 2]))
    end = T[-1, 0] + T[-1, 1]
    bars = int(T[-1, 0] // b) + 1
    center = int(np.median(T[:, 2]))
    chords = synth.chords(T, b, bars, r)
    span = r.choice([1, 2, 3, 4, 6, 8]) * b
    shift = int(r.choice([0, 12, 12, -12]))
    high = center + shift
    width = r.choice([12, 16, 24])
    vel = r.integers(50, 100, 2)
    joint = r.random() < 0.45

    def lead(t):
        return int(t // span) % 2

    L = []

    def note(t, d, p, z, y):
        if z:
            p += 12 * round((high - p) / 12) if abs(high - p) > width / 2 else 0
        return (t, d, p, vel[z], z, y)

    for t, d, p in T:
        who = lead(t)
        L.append(note(t, d * 0.93, p + shift * who, who, 1))
    bass = str(r.choice(["held", "block", "arp", "oom", "walk", "motif", "ost"]))
    for t, d, p in synth.layer(r, T, chords, b, bars, center - int(r.integers(9, 21)), bass):
        if t < end and (joint or lead(t)):
            L.append(note(t, d, p, 0, 0))
    k = str(r.choice(["third", "held", "motif", "echo", "ost", "fill", "walk"]))
    last = -1
    for t, d, p in sorted(synth.layer(r, T, chords, b, bars, high, k)):
        if t >= end or lead(t) or t < last or r.random() < 0.1:
            continue
        L.append(note(t, d, p, 1, 0))
        last = t + d - 0.05
    return np.array(L), b


@cache
def scores():
    D = [
        x
        for f in sorted((data / "more/X2").rglob("*.mxl"))
        if not isinstance((x := twos.duo((str(f), f.stem, ""))), str)
    ]
    if len(D) != 710:
        raise ValueError("Expected the archived PDMX subset with 710 usable scores")
    order = np.random.default_rng(21).permutation(len(D))
    return [D[j] for j in order[100:]]


@cache
def pairs():
    return sum(
        [pickle.load((data / "m101" / (name + ".pkl")).open("rb")) for name in ["big", "big2"]], []
    )


@cache
def blocks(name):
    f = Path(music21.__file__).parent / "corpus/essenFolksong" / (name + ".abc")
    return re.split("(?m)(?=^X:)", f.read_text(errors="replace"))


def rebuild(case):
    tag, name, idx = case.split("_")
    i = int(idx)
    if name in ("syn", "pop") and tag != "audit":
        r = np.random.default_rng(18502 + i)
        return (pop if name == "pop" else synthetic)(i, r)
    if name == "compact":
        collections = (
            ["irl", "han1", "dva0", "lux"] if tag == "audit" else ["altdeu10", "boehme10", "erk10"]
        )
        file, block = divmod(i, 10000)
        t = blocks(collections[file])[block]
        s = music21.converter.parseData(t, format="abc")
        a = np.array(
            [
                (float(n.offset), float(n.quarterLength), n.pitch.midi)
                for n in s.flatten().notes
                if n.isNote and n.quarterLength > 0
            ]
        )
        return arrange(a, np.random.default_rng(91007 + i))
    if name == "piano":
        src = (clas.RPR + clas.CPR + clas.RDEV + clas.CDEV)[i]
        A, y, b = clas.make(
            src, ["hands", "shared", "fills"][i % 3], np.random.default_rng(91007 + i)
        )
        return np.c_[A, y], b
    if name == "pop":
        A, y = base.two(base.read(base.PRACT[650 + i]))
        if i % 2:
            A = base.share(A, "half", np.random.default_rng(91007 + i))
        return np.c_[A, y], 4
    if name == "hand":
        A, y = base.two(base.read(base.PRACT[i]))
        ix = A[:, 0] < 72
        A, y = clas.hand(np.random.default_rng(777 + i), A[ix], y[ix], 0, 1, 4.0)
        return np.c_[A, y], 4
    if name == "score":
        src = scores()[i - 100 if tag == "audit" else i]
        rows = v.solo((800000 + i, src, "", False))
    elif name == "pair":
        rows = v.pair((800000 + i, pairs()[i], "", False))
    else:
        raise ValueError(case)
    _, _, N, y, bar, _ = rows[0]
    ix = (N[:, 0] < 72) & (y >= 0)
    return np.c_[N[ix], y[ix]], bar


def prepare(case):
    N, b = rebuild(case)
    pl = []
    ys = []
    for p in [0, 1]:
        rows = N[N[:, 4] == p]
        pl.append([tuple(z[:4]) for z in rows])
        ys.append(rows[:, 5])
    n = F.Notes.of(pl, (b, 4))
    y = np.array([ys[p][j] for p, j in n.source]).astype(bool)
    return n, inputs(n), y


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(exist_ok=True, parents=True)
    for row in csv.DictReader((here / "splits.csv").open()):
        case = row["case"]
        target = dest / (case + ".pkl")
        if not target.exists():
            record = prepare(case)
            with target.open("wb") as f:
                pickle.dump(record, f, 5)
