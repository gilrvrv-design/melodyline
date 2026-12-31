"""POP909's songs that are not test songs, in one part, with melodyline's clues: prep.py <POP909 folder> <checked_hint/songs.csv> <out folder>"""
import csv, glob, os, sys
from multiprocessing import Pool
import mido, numpy as np
from melodyline.clues import note_clues
from melodyline.notes import Notes


def song(a):
    q, out = a; m = mido.MidiFile(q); N = []
    for tr in m.tracks:
        t = 0; on = {}
        for x in tr:
            t += x.time
            if x.type == "note_on" and x.velocity: on.setdefault(x.note, []).append(t)
            elif x.type in ("note_on", "note_off") and on.get(x.note): a = on[x.note].pop(0); N.append((a / m.ticks_per_beat, (t - a) / m.ticks_per_beat, x.note, 64, tr.name == "MELODY"))
    N.sort(key=lambda n: (n[0], n[2])); notes = Notes.of([[n[:4] for n in N]], (4, 4))
    np.savez_compressed(os.path.join(out, os.path.basename(q)[:3] + ".npz"), players=np.array([(0, *n[:4]) for n in N], float), clues=note_clues(notes).astype(np.float32),
                        truth=np.array([N[i][4] for _, i in notes.source], int))


if __name__ == "__main__":
    test = {r["work"] for r in csv.DictReader(open(sys.argv[2])) if r["kind"] == "pop_piano"}; os.makedirs(sys.argv[3], exist_ok=True)
    Q = [q for q in sorted(glob.glob(sys.argv[1] + "/*/???.mid")) if os.path.basename(q)[:3] not in test]; print(len(Q), "songs;", len(test), "test songs left out", flush=True)
    with Pool(3) as p: p.map(song, [(q, sys.argv[3]) for q in Q], chunksize=2)
