"""melodyline on POP909 songs it never learned from, as the published two-class task:
the three tracks as one stream of notes, each note melody or not."""
import sys, os, json
import numpy as np, mido
from melodyline import find_melody

ROOT, OUT = sys.argv[1], sys.argv[2]
perm = np.random.default_rng(909).permutation(909)   # training/data/base.py
sealed = [int(i) + 1 for i in perm[60:160]]          # SEALED: [:50] the exam, [50:] never used

def tracks(path):
    mid = mido.MidiFile(path); out = {}
    for tr in mid.tracks:
        name = tr.name.strip().upper(); t = 0; on = {}; notes = []
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0: on.setdefault(m.note, []).append((t, m.velocity))
            elif m.type in ("note_off", "note_on") and on.get(m.note):
                s, v = on[m.note].pop(0); notes.append((s / mid.ticks_per_beat, max((t - s) / mid.ticks_per_beat, 1 / 32), m.note, v))
        if notes: out[name] = notes
    return out

rows = []
for n, sid in enumerate(sealed):
    T = tracks(f"{ROOT}/{sid:03d}/{sid:03d}.mid")
    if "MELODY" not in T or "PIANO" not in T: print("skip", sid, list(T)); continue
    notes = []; label = []
    for name in ("MELODY", "BRIDGE", "PIANO"):
        for s, d, p, v in T.get(name, []):
            notes.append((s, d, p, 64)); label.append(name)
    order = sorted(range(len(notes)), key=lambda i: (notes[i][0], notes[i][2]))
    notes = [notes[i] for i in order]; label = np.array([label[i] for i in order])
    found = find_melody([notes], (4, 4))
    pred = np.zeros(len(notes), bool); pred[[i for _, i in found]] = True
    # skyline: the highest note at each onset
    on = np.array([round(x[0] * 24) for x in notes]); pit = np.array([x[2] for x in notes]); sky = np.zeros(len(notes), bool)
    for o in np.unique(on):
        idx = np.where(on == o)[0]; sky[idx[np.argmax(pit[idx])]] = True
    rows.append({"song": sid, "never_used": n >= 50, "n": len(notes),
                 **{f"{m}_{k}": [int((pr & t).sum()), int(pr.sum()), int(t.sum())]
                    for m, pr in (("ml", pred), ("sky", sky))
                    for k, t in (("vocal", label == "MELODY"), ("both", label != "PIANO"))}})
    print(sid, len(notes), rows[-1]["ml_vocal"], rows[-1]["ml_both"], flush=True)
json.dump(rows, open(OUT, "w"))
