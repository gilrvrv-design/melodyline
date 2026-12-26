"""Additional examples for the context classifiers. Only rebuild entries in stages.csv."""

import csv, io, json, pickle, sys, zipfile
from pathlib import Path
import numpy as np
from prepare import inputs, here, F
import pdmx


def generate(i):
    r = np.random.default_rng(299312 + i)
    b = int(r.choice([2, 3, 4, 4, 4, 5, 6]))
    m = r.choice([0, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16]) or 3
    key = int(r.integers(48, 78))
    scale = r.choice([[0, 2, 4, 5, 7, 9, 11], [0, 2, 3, 5, 7, 8, 10], [0, 2, 4, 5, 7, 9, 10]])

    def pitch(d):
        return int(key + scale[d % 7] + 12 * (d // 7))

    lead = r.integers(0, 2)
    lower = r.random() < 0.15
    base = int(
        r.choice([-14, -11, -10, -9, -8, -7, -6, -5, -4]) if not lower else r.choice([3, 4, 6, 7])
    )
    pace = float(r.choice([0.5, 1, 1, 1, 1.5, 2]))
    unit = float(r.choice([1, b, b / 2, b / 2, 2, 1, 2 * b]))
    if lower:
        unit = max(unit, 1.0)
    chord = int(r.choice([1, 1, 1, 1, 1, 2, 3, 3, 4]))
    if lower:
        chord = min(chord, 2)
    mode = r.choice(["held", "short", "none", "none", "solo", "solo", "solo", "gap", "middle"])
    swap = r.random() < 0.24
    fill = r.random() < 0.2
    regular = r.random() < 0.6
    period = int(r.integers(3, 12))
    inc = r.choice([-4, -3, -2, -2, -1, -1, 0, 0, 1, 1, 2, 2, 3, 4], size=period)
    mot = np.clip(np.cumsum(inc), -4, 6)
    bass = r.choice([0, -3, 3, 4, -1, 2, 1], size=r.integers(1, 8))
    velocity = int(r.integers(50, 108))
    dynamic = r.choice([0, 0, 0, 6, 15])
    leg = r.choice([0.6, 0.75, 0.85, 0.9, 0.95, 1.0])
    velshift = r.choice([-8, 0, 0, 0, 4, 12])
    L = []

    def add(t, d, p, j, y):
        v = np.clip(velocity + r.integers(-dynamic, dynamic + 1) + y * velshift, 20, 127)
        L.append([t, d, p, v, j, y])

    t = 0
    z = 0
    if mode in ("held", "short"):
        d = float(r.choice([0.5, 1, 1.5, 2, b, b * 2]))
        add(0, d * r.uniform(0.7, 1.0), pitch(base + r.integers(-4, 4)), 1 - lead, 0)
        t = d

    def interlude(t):
        length = int(r.choice([1, 1, 2])) * b
        k = int(r.choice([2, 3, 4, 5, 6, 8]))
        for j in range(k):
            add(t + j * length / k, length / k * leg, pitch(base + r.integers(-2, 6)), 1 - lead, 1)
        return t + length

    if mode == "solo" and r.random() < 0.6:
        t = interlude(t)
    steps = int(r.choice([1, 2, 3, 4, 8]))
    for a in range(0, m, steps):
        if a and (mode == "solo" or mode == "middle" and a <= steps):
            t = interlude(t)
        if a and mode == "gap":
            d = float(r.choice([1, 2, b]))
            add(t, d * leg, pitch(base), 1 - lead, 0)
            t += d
        if a and swap and r.random() < 0.6:
            lead = 1 - lead
        end = t + min(m - a, steps) * b
        u = t
        while u < end:
            d = min(pace if regular else float(r.choice([0.5, 0.5, 1, 1, 1, 1.5, 2])), end - u)
            add(u, d * leg, pitch(mot[z % period]), lead, 1)
            u += d
            z += 1
            if not regular and r.random() < 0.08:
                u += 0.5
        j = 0
        while t < end:
            d = min(unit, end - t)
            which = base + bass[j % len(bass)]
            if r.random() > 0.07:
                for h in range(chord):
                    add(t, d * leg, pitch(which + 2 * h), 1 - lead, 0)
                if fill and d >= 1:
                    add(t + d / 2, d * 0.38, pitch(which + r.choice([2, 4, 7])), 1 - lead, 0)
            j += 1
            t += d
    return np.array(L, float), b


def load_arch(f):
    try:
        with zipfile.ZipFile(io.BytesIO(archive.read(f))) as z:
            name = next(k for k in z.namelist() if k.endswith(".xml") and "META" not in k)
            if z.getinfo(name).file_size > 30000000:
                return None
            parts = [pdmx.part(p) for p in pdmx.ET.fromstring(z.read(name)).findall("part")]
        if len(parts) != 2:
            return
        parts.sort(key=lambda p: -p[2])
        (v, b, count), (a, t, c) = parts
        if not (
            count > 20
            and count >= len(v) * 0.45
            and c <= len(a) * 0.1
            and len(v) >= 40
            and len(a) >= 60
        ):
            return
        if len(set(e[0] for e in v)) < 0.95 * len(v):
            return
        V = np.array(sorted(v))
        return V, np.array(sorted(a)), b
    except Exception:
        return


def compose(v, a, b, i):
    r = np.random.default_rng(i + 810290)
    while b > 6:
        b /= 2
        v[:, :2] *= 0.5
        a[:, :2] *= 0.5
    while b < 2:
        b *= 2
        v[:, :2] *= 2
        a[:, :2] *= 2
    t = max(0, (v[0, 0] // b - r.integers(0, 4)) * b)
    end = t + r.choice([8, 12, 16, 20, 28]) * b
    v = v[(v[:, 0] >= t) & (v[:, 0] < end)]
    a = a[(a[:, 0] >= t) & (a[:, 0] < end)]
    if len(v) < 8 or len(a) < 8:
        return
    # Render combinations of speech-like dynamics, register changes, entrances and breaks
    v[:, 0] -= t
    a[:, 0] -= t
    if r.random() < 0.5:
        idx = np.unique(a[:, 0], return_index=True)[1]
        a = a[idx]
    P = np.zeros(len(v))
    Q = np.ones(len(a))
    choice = i % 4
    period = r.choice([0.5, 1, 2, 3, 4, 8]) * b
    if choice in (1, 2):
        P = (v[:, 0] // period) % 2
        Q = 1 - ((a[:, 0] // period) % 2)
    if choice == 1:
        v[:, 2] += P * int(r.choice([0, 12, -12]))
    if choice == 3:
        # Melody is exchanged within a single-line pair. Remove accompaniment collisions.
        P = (v[:, 0] // period) % 2
        a = a[~np.isin(a[:, 0], v[P == 1, 0])]
        Q = np.ones(len(a))
    if r.random() < 0.35:
        a[:, 2] += 12 * round(
            (np.mean(v[:, 2]) + r.choice([-15, -9, -5, 4, 8, 10]) - np.mean(a[:, 2])) / 12
        )
    base = r.integers(50, 95)
    noise = int(r.choice([0, 0, 6, 12, 16]))
    shift = int(r.choice([0, 0, 4, 9, 15, 20, 25]))
    T = np.c_[
        v,
        np.clip(base + shift + r.integers(-noise, noise + 1, len(v)), 25, 124),
        P,
        np.ones(len(v)),
    ]
    A = np.c_[a, base + r.integers(-noise, noise + 1, len(a)), Q, np.zeros(len(a))]
    N = np.r_[T, A]
    N[:, 2] += r.integers(-7, 7)
    return N, b


def build(case):
    if case in labelled:
        key, i = labelled[case]
        with np.load(data / "labelled" / (key + ".npz")) as z:
            a, end = z["first"][i : i + 2]
            N = z["notes"][a:end].astype(float)
            y = z["melody"][a:end] == 1
            chosen = (N[:, 0] < 120) & (np.arange(len(y)) < 750)
            return np.c_[N[chosen], y[chosen]], float(z["bar"][i])
    i = int(case.rsplit("_", 1)[1])
    if "_short_" in case:
        return generate(i)
    v, a, b = load_arch(sources[case])
    return compose(v, a, b, i)


if __name__ == "__main__":
    dest, data, archive_path = map(Path, sys.argv[1:])
    sources = json.loads((here / "sources.json").read_text())
    labelled = json.loads((here / "extra.json").read_text())
    with zipfile.ZipFile(archive_path) as archive:
        for row in csv.DictReader((here / "stages.csv").open()):
            case = row["case"]
            target = dest / (case + ".pkl")
            if target.exists():
                continue
            N, b = build(case)
            parts = []
            ys = []
            for j in np.unique(N[:, 4]):
                rows = N[N[:, 4] == j]
                parts.append(rows[:, :4].tolist())
                ys.append(rows[:, 5])
            n = F.Notes.of(parts, (b, 4))
            y = np.array([ys[p][j] for p, j in n.source], bool)
            with target.open("wb") as fp:
                pickle.dump((n, inputs(n), y), fp, 5)
