"""Learns which track names go with the part that sings, and shows each T on the choosing files.
fit.py parts.pkl names.json"""
import sys, os, re, json, pickle, hashlib, unicodedata, collections
import numpy as np
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "sources"))
from lakh import MEL, NOT
from melodyline.names import INSTRUMENTS as GM_NAMES
FLAGS = ("<no name>", "<an instrument's name>", "<first track>", "<several channels>")
plain = lambda s: unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
letters = lambda s: re.sub(r"[^a-z]", "", plain(s))
INSTRUMENTS = {letters(g) for g in GM_NAMES.split("|")}
def words(name): return [w for w in re.split(r"[^a-z]+", plain(name or "")) if len(w) > 1]
def said(name, first, shared):
    """What the model reads of a part's track: its name's words and the four facts."""
    flags = [not (name or "").strip("\x00 "), letters(name or "") in INSTRUMENTS, first, shared]
    return sorted({*words(name), *(f for f, on in zip(FLAGS, flags) if on)})
def song(q):
    t = re.sub(r"\.\d+$", "", os.path.basename(q)[:-4]) if "/g/" not in q else os.path.basename(q)[:-4].split("__", 2)[2]
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\b(the|a|an|and|feat.*|ft.*)\b", "", re.sub(r"\(.*?\)|\[.*?\]", "", plain(t))))
def group(q):
    """test (the songs of exam9, as the first round's `held`), learn or choose."""
    h = int(hashlib.md5(song(q).encode()).hexdigest(), 16)
    return "test" if h % 100 < 4 else ("learn" if (h // 100) % 10 < 7 else "choose")
def named(parts, chance, t):
    """The part named: the likeliest by its name among those of 60 notes or more, if alone at the top and at t or more."""
    c = sorted(((chance(said(n, f, s)), k) for k, n, cnt, f, s, y in parts if cnt >= 60), reverse=True)
    if len(parts) < 3 or not c or c[0][0] < t or (len(c) > 1 and c[1][0] == c[0][0]): return None
    return c[0][1]
if __name__ == "__main__":
    O = pickle.load(open(sys.argv[1], "rb")); G = collections.defaultdict(list)
    for q, parts in O: G[group(q)].append((q, parts))
    print({k: len(v) for k, v in G.items()}, flush=True)
    rows = [(said(n, f, s), y, 1 / len(parts)) for q, parts in G["learn"] for k, n, cnt, f, s, y in parts if cnt >= 20]
    seen = collections.Counter(w for r in rows for w in r[0]); vocab = sorted(w for w, c in seen.items() if c >= 5); at = {w: i for i, w in enumerate(vocab)}
    X = np.zeros((len(rows), len(vocab)), np.float32)
    for i, r in enumerate(rows): X[i, [at[w] for w in r[0] if w in at]] = 1
    m = LogisticRegression(C=1.0, max_iter=2000).fit(X, [r[1] for r in rows], sample_weight=[r[2] for r in rows])
    weight = dict(zip(vocab, m.coef_[0].round(4).tolist())); start = round(float(m.intercept_[0]), 4)
    json.dump({"start": start, "weight": weight}, open(sys.argv[2], "w"), indent=0, sort_keys=True)
    chance = lambda ws: 1 / (1 + np.exp(-(start + sum(weight.get(w, 0.0) for w in ws))))
    top = sorted(weight.items(), key=lambda x: -x[1]); print(len(rows), "parts,", len(vocab), "words | for:", top[:14], "| against:", top[-10:], flush=True)
    C = G["choose"]; sings = lambda parts, k: any(p[0] == k and p[5] for p in parts)
    for t in (0.5, 0.6, 0.7, 0.8, 0.9):
        got = [(named(parts, chance, t), parts) for q, parts in C]; hit = [sings(parts, k) for k, parts in got if k]
        print(f"T {t}: named in {len(hit)} of {len(C)} choosing files ({len(hit) / len(C):.1%}), the singer's in {np.mean(hit):.1%}", flush=True)
    def listed(parts):
        c = [k for k, n, cnt, f, s, y in parts if MEL.search(n or "") and not NOT.search(n or "") and cnt >= 60]
        return c[0] if len(c) == 1 and len(parts) >= 3 else None
    hit = [sings(parts, k) for k, parts in ((listed(parts), parts) for q, parts in C) if k]
    print(f"the first round's list: named in {len(hit)} of {len(C)} ({len(hit) / len(C):.1%}), the singer's in {np.mean(hit):.1%}")
