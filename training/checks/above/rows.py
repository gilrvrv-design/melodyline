"""PDMX files of four to twelve parts under the titles of tunes with a believed melody: rows.py -> rows.json"""
import csv, re, json, pickle, collections, sys
SC = "/tmp/claude-0/s/910613016544/scratchpad/simple/code"; sys.path.insert(0, SC)
from names import R; from names2 import R2
csv.field_size_limit(10**9); L = pickle.load(open(SC + "/lines.pkl", "rb")); X = pickle.load(open(SC + "/excl.pkl", "rb"))
bad = set(pickle.load(open(SC + "/cand.pkl", "rb"))["bad"])
C = {k: re.compile(v) for k, v in {**R, **R2}.items()}; E = [re.compile(v) for v in X["titles"]]; HOLY = re.compile(r"holy.?,?.?holy|nicaea")
norm = lambda t: re.sub(r"[^a-z0-9]+", " ", re.split(r" - |\(|:|\[", t.lower())[0]).strip()
rows = []; why = collections.Counter()
for d in csv.DictReader(open("/tmp/claude-0/s/910613016544/scratchpad/more/pdmx.csv")):
    nt = int(float(d["n_tracks"] or 0)); b = float(d["song_length.bars"] or 0)
    if not (4 <= nt <= 12 and 8 <= b <= 300): continue
    t = (d["title"] + " | " + d["song_name"]).lower(); k = next((k for k, c in C.items() if c.search(t)), None) or ("g:" + norm(d["title"]))
    if not L.get(k): continue
    if k in bad: why["tune like learned material"] += 1; continue
    if HOLY.search(t): why["holy, holy, holy"] += 1; continue
    if any(e.search(t) or e.search(t.replace(" ", "-")) for e in E): why["a title of the exams or the Hub"] += 1; continue
    if d["mxl"].split("mxl/", 1)[1] in X["files"]: why["file in a training or test list"] += 1; continue
    rows.append(dict(tune=k, **{x: d[x] for x in ("path", "mxl", "n_tracks", "title", "song_name", "artist_name", "song_length.bars", "n_notes", "genres")}))
json.dump(rows, open("rows.json", "w")); print(len(rows), "files of", len({r["tune"] for r in rows}), "tunes", dict(why))
