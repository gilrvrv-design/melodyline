"""Stage 2 examples: the stage 1 chances of a piece (from the half model that did not learn
from it) read again in the music around each note. Usage: prep2.py <halves.pkl> <out folder>"""
import os, sys, pickle, collections
import numpy as np
from multiprocessing import Pool
sys.argv, ARGS = [sys.argv[0], "/dev/null"], sys.argv
import prep
from prep import *
from halves import half
from fit import tidy
from melodyline.notes import Notes
from melodyline.clues import note_clues
from melodyline.context import chances_around
from melodyline.finder import _trees, MISSING
MODELS, OUT2 = ARGS[1], ARGS[2]; M = None

def stage2(stream, sig, part):
    global M
    if M is None: M = pickle.load(open(MODELS, "rb"))
    notes = Notes.of([stream], sig); first, second = _trees()
    clues = note_clues(notes); clean = np.nan_to_num(clues, nan=MISSING)
    initial = first.chance(clean); context = chances_around(notes, initial); chance = second.chance(context)
    F = tidy(np.hstack([clean, initial[:, None], context, chance[:, None]]).astype(np.float32))
    sung = M[part, "sung"].predict_proba(F)[:, 1]; both = M[part, "both"].predict_proba(F)[:, 1]
    around = [chances_around(notes, c)[:, : context.shape[1] // 2] for c in (sung, both)]   # one player: both halves alike
    G = tidy(np.hstack([F, sung[:, None], both[:, None], *around]).astype(np.float32))
    back = np.array([i for _, i in notes.source]); out = np.empty_like(G); out[back] = G
    return out

def work2(job):
    name, val, stream, y, sig, seed = job
    path = f"{OUT2}/{name}.npz"
    if os.path.exists(path): return name
    try: G = stage2(stream, sig, "all" if val else "ab"[1 - half(name)])
    except Exception as e: return f"FAILED {name} {type(e).__name__} {e}"
    y = np.asarray(y, np.int8); S = np.asarray(stream, np.float32); alone = np.zeros(len(y), bool)
    if not val and len(G) > KEEP:
        k = np.sort(np.random.default_rng(seed + 7).choice(len(G), KEEP, replace=False)); G, y, alone = G[k], y[k], alone[k]
    np.savez(path, F=G, y=y, alone=alone, stream=S if val else S[:0], sig=np.array(sig))
    return name

if __name__ == "__main__":
    os.makedirs(OUT2, exist_ok=True)
    jobs = [j for i in list(PRACT) + list(DEV) if (j := pop_job(i, False))] + [j for i in SEEN if (j := pop_job(i, True))]
    for file, kinds, most in (("d.pkl", ("cmu",), 150), ("d2.pkl", ("cla", "rag"), 120), ("d5.pkl", ("lied",), 200), ("d8.pkl", ("duo",), 200)):
        jobs += record_jobs(file, kinds, most)
    print(len(jobs), flush=True)
    with Pool(3) as p:
        for n, name in enumerate(p.imap_unordered(work2, jobs, chunksize=2)):
            if name.startswith("FAILED") or n % 100 == 0: print(n, name, flush=True)
    print("done", flush=True)
