"""More classical pieces and rags to choose by: those with no plain version, and the "dev" ones; as prep2.py makes them.
Usage: extra.py <halves.pkl> <x1 folder> <out folder>"""
import os, sys, glob, pickle
ARGS = sys.argv; sys.argv = [ARGS[0], ARGS[1], ARGS[3]]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "round2"))
import prep, prep2
from multiprocessing import Pool
if __name__ == "__main__":
    os.makedirs(ARGS[3], exist_ok=True)
    had = {os.path.basename(f)[:-4] for f in glob.glob(ARGS[2] + "/*.npz")}
    prep.PLAIN = ("shared",)
    jobs = []
    for j in prep.record_jobs("d2.pkl", ("cla", "rag", "devcla", "devrag"), 10**6):
        name = j[0].replace("dev", "")
        if name not in had: jobs.append((name, True, *j[2:]))
    print(len(jobs), flush=True)
    with Pool(3) as p:
        for name in p.imap_unordered(prep2.work2, jobs, chunksize=2):
            if name.startswith("FAILED"): print(name, flush=True)
    print("done", flush=True)
