"""The highest note and the part picker on the 42 orchestral excerpts, beside melodyline.

From the repository root, with the songs checkout beside it:
  python benchmark/independent/scripts/partsys.py <songs>/labelled picker.pkl
  PYTHONPATH=src python benchmark/independent/scripts/orchestra_others.py <songs>/files/more/H picker.pkl benchmark/orchestra_others.csv
Same excerpts, right answers and scoring as training/fit/orchestra.py. Needs lxml and scikit-learn."""
import csv
import pickle
import sys
from pathlib import Path

import numpy as np

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "training/fit"), str(ROOT / "benchmark/independent/scripts")]
import orchestra as O  # noqa: E402
import partsys  # noqa: E402

from melodyline import find_melody  # noqa: E402


def main(scores, picker, out):
    model = pickle.load(open(picker, "rb"))
    rows = []
    for skip, measures in ((0, "1-40"), (O.MEASURES, "41-80")):
        for name, players, sig, notes, truth in O.examples(Path(scores), True, skip):
            keys = O.keys(notes)

            def f1(chosen):
                chosen = {keys[i] for i in chosen}
                return round(200 * len(chosen & truth) / (len(chosen) + len(truth)), 2)

            place = {pair: i for i, pair in enumerate(notes.source)}
            top = {}
            for i, (onset, _) in enumerate(keys):
                if onset not in top or notes.pitch[top[onset]] < notes.pitch[i]:
                    top[onset] = i
            table = np.column_stack([notes.start, notes.dur, notes.pitch, notes.vel, notes.player])
            picks = partsys.picks(table, notes.bar, model)
            mine = [place[p] for p in find_melody(players, sig)]
            rows.append([measures, name, len(players), f1(mine), f1(top.values())] + [f1(map(int, p)) for p in picks])
    head = "measures movement parts melodyline highest_note picker_song_all picker_song_top picker_bar_all picker_bar_top"
    with open(out, "w", newline="") as f:
        csv.writer(f).writerows([head.split(), *rows])
    draw = np.random.default_rng(0).integers(0, 21, (10000, 21))
    for m in ("1-40", "41-80"):
        a = np.array([r[3:] for r in rows if r[0] == m])
        print(m, len(a), "movements")
        for j, k in enumerate(head.split()[3:]):
            d = a[:, 0] - a[:, j]
            low, high = np.percentile(d[draw].mean(1), [2.5, 97.5])
            print(f"  {k:16}{a[:, j].mean():6.2f}  melodyline leads by {d.mean():6.2f} ({low:.2f} to {high:.2f}); ahead {(d > 0.005).sum()}, level {(abs(d) <= 0.005).sum()}, behind {(d < -0.005).sum()}")


if __name__ == "__main__":
    main(*sys.argv[1:])
