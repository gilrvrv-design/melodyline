"""Every part of the Lakh files told by their words: its track's name, what else is known of the track, and whether it
sings. parts.py lakh.pkl out.pkl   (run where lakh.pkl's paths lead)"""
import sys, pickle, collections, mido
from multiprocessing import Pool
def one(a):
    q, sung = a
    try: m = mido.MidiFile(q, clip=True)
    except Exception: return None
    count = collections.Counter(); names = {}
    for i, t in enumerate(m.tracks):
        for x in t:
            if x.type == "note_on" and x.velocity and x.channel != 9: count[i, x.channel] += 1
            elif x.type == "track_name": names.setdefault(i, x.name)
    shared = collections.Counter(t for t, _ in count)
    return q, [(k, names.get(k[0]), n, k[0] == 0, shared[k[0]] > 1, k in sung) for k, n in count.items()]
if __name__ == "__main__":
    R = pickle.load(open(sys.argv[1], "rb"))
    J = [(q, {tuple(x) for x in r[2]}) for q, r in R.items() if not isinstance(r, str) and r[0] == "words"]
    with Pool(3) as p: O = [o for o in p.imap_unordered(one, J, chunksize=32) if o]
    pickle.dump(O, open(sys.argv[2], "wb")); print(len(O), "files", sum(len(o[1]) for o in O), "parts", sum(x[5] for o in O for x in o[1]), "sing")
