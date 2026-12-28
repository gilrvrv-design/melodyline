"""One-stream examples: every note of a piece given to one player, run through melodyline's
first and second trees; what they read and say is kept for the new trees to learn from.
Usage: prep.py <out folder>
Second round: plain versions of more kinds, and the piece's own numbers in front (piece.py)."""
import os, sys, pickle, glob, collections
import numpy as np, mido
from multiprocessing import Pool
from melodyline.notes import Notes
from melodyline.clues import note_clues
from melodyline.context import chances_around
from melodyline.finder import _trees, MISSING
from piece import piece

W = os.environ["MELODYLINE_WORK"]; OUT = sys.argv[1]; KEEP = 350
PLAIN = ("plain", "one", "hands", "cmu", "folk")  # the versions as written
SOURCES = (("d.pkl", ("cmu", "folk"), 300), ("d2.pkl", ("cla", "rag"), 300), ("d5.pkl", ("lied", "pdmx"), 300), ("d8.pkl", ("duo",), 300))
POP = sorted(glob.glob(W + "/blind/*/POP909/???/???.mid"))
_p = np.random.default_rng(909).permutation(len(POP))   # as training/data/base.py
SEEN, SEALED, DEV, PRACT = _p[:60], _p[60:160], _p[160:200], _p[200:]

def pop_tracks(path):
    mid = mido.MidiFile(path); out = {}
    for tr in mid.tracks:
        t = 0; on = {}; notes = []
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0: on.setdefault(m.note, []).append((t, m.velocity))
            elif m.type in ("note_off", "note_on") and on.get(m.note):
                s, v = on[m.note].pop(0); notes.append((s / mid.ticks_per_beat, max((t - s) / mid.ticks_per_beat, 1 / 32), m.note, v))
        if notes: out[tr.name.strip().upper()] = notes
    return out

def features(stream, sig):
    """What the trees read and say of each note of ``stream`` (start, dur, pitch, velocity),
    in the stream's own order."""
    notes = Notes.of([stream], sig)
    first, second = _trees()
    clues = note_clues(notes); clean = np.nan_to_num(clues, nan=MISSING)
    initial = first.chance(clean); context = chances_around(notes, initial); chance = second.chance(context)
    F = np.hstack([np.tile(piece(stream), (len(clean), 1)), clean, initial[:, None], context, chance[:, None]]).astype(np.float32)
    back = np.array([i for _, i in notes.source])
    out = np.empty_like(F); out[back] = F
    alone = np.zeros(len(F), bool); alone[back] = notes.alone
    return out, alone

def work(job):
    name, val, stream, y, sig, seed = job
    path = f"{OUT}/{name}.npz"
    if os.path.exists(path): return name
    try:
        F, alone = features(stream, sig)
    except Exception as e:
        return f"FAILED {name} {type(e).__name__} {e}"
    y = np.asarray(y, np.int8); S = np.asarray(stream, np.float32)
    if not val and len(F) > KEEP:
        k = np.sort(np.random.default_rng(seed).choice(len(F), KEEP, replace=False)); F, y, alone = F[k], y[k], alone[k]
    np.savez(path, F=F, y=y, alone=alone, stream=S if val else S[:0], sig=np.array(sig))
    return name

def pop_job(i, val):
    T = pop_tracks(POP[i])
    if "MELODY" not in T or "PIANO" not in T: return None
    r = np.random.default_rng(1000 + int(i)); flat = val or r.random() < 0.5
    rows = [(s, d, p, 64 if flat else v, c) for n, c in (("MELODY", 2), ("BRIDGE", 1), ("PIANO", 0)) for s, d, p, v in T.get(n, [])]
    rows.sort(key=lambda x: (x[0], x[2]))
    return (f"pop_{i:03d}", val, [x[:4] for x in rows], [x[4] for x in rows], (4, 4), int(i))

def record_jobs(file, kinds, most):
    R = pickle.load(open(f"{W}/sh/{file}", "rb")); seen = collections.Counter(); jobs = []
    for r in R:
        kind = r[1].split(":")[0]
        if kind not in kinds or r[1].split(':')[-1] not in PLAIN or r[0] in seen or sum(1 for s in seen if seen[s] == kind) >= most: continue
        N, y, bar = np.asarray(r[2], float), np.asarray(r[3]), float(r[4])
        if len(N) < 80 or len(N) > 6000 or (y == -1).any() or y.sum() < 20: continue
        seen[r[0]] = kind
        order = np.lexsort((N[:, 2], N[:, 0])); N, y = N[order], y[order]
        sig = (int(bar), 4) if bar == int(bar) and 1 < bar < 13 else (4, 4)
        val = r[0] % 7 == 0
        flat = val or r[0] % 2 == 0
        stream = [(float(s), float(d), int(p), 64 if flat else int(max(1, min(127, v)))) for s, d, p, v in N[:, :4]]
        jobs.append((f"{kind}_{r[0]}", val, stream, (y.astype(int) * 2).tolist(), sig, int(r[0])))
    del R
    return jobs

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs = [j for i in list(PRACT) + list(DEV) if (j := pop_job(i, False))] + [j for i in SEEN if (j := pop_job(i, True))]
    print("pop", len(jobs), flush=True)
    for file, kinds, most in SOURCES:
        new = record_jobs(file, kinds, most); jobs += new
        print(file, len(new), collections.Counter(j[0].split("_")[0] for j in new), sum(j[1] for j in new), "val", flush=True)
    with Pool(3) as p:
        for n, name in enumerate(p.imap_unordered(work, jobs, chunksize=2)):
            if name.startswith("FAILED") or n % 100 == 0: print(n, name, flush=True)
    print("done", flush=True)
