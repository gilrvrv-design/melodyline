"""Prints the tables of README.md from the score files beside it: python table.py (needs numpy)"""

import csv
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SHOWN = [
    "melodyline",
    "picker_bar_all",
    "picker_bar_top",
    "melodyline_merged",
    "cnn_mozart_mono",
    "lstom_released_pitch_mono",
    "highest_note",
]


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def show(name, group, unit):
    """Mean F1 of each system, and melodyline's lead with a 95% bootstrap interval over
    songs, pieces or tunes."""
    f1 = {k: np.array([float(r[k]) for r in group]) for k in SHOWN if k in group[0]}
    print(f"\n{name} ({len(group)} files)")
    units, which = np.unique([unit(r) for r in group], return_inverse=True)
    draws = np.random.default_rng(0).integers(0, len(units), (10000, len(units)))
    size = np.bincount(which)
    for k, v in f1.items():
        lead = f1["melodyline"] - v
        means = np.bincount(which, lead)[draws].sum(1) / size[draws].sum(1)
        low, high = np.percentile(means, [2.5, 97.5])
        print(
            f"  {k:28}{v.mean():7.2f}"
            + (
                ""
                if k == "melodyline"
                else f"   melodyline leads by {lead.mean():6.2f} ({low:.2f} to {high:.2f})"
            )
        )


if __name__ == "__main__":

    def n(r):
        return int(r["players"])

    R = rows("random_scores.csv")

    def song(r):
        return r["lakh_md5"]

    show("Random songs", R, song)
    for low, high, name in (
        (3, 4, "3 or 4 players"),
        (5, 8, "5 to 8 players"),
        (9, 99, "9 or more players"),
    ):
        show("Random songs, " + name, [r for r in R if low <= n(r) <= high], song)
    for how in ("lyrics", "track name"):
        show(
            "Random songs, singer known by " + how,
            [r for r in R if r["singer_known_by"] == how],
            song,
        )
    V = rows("versions_scores.csv")

    def piece(r):
        return r["file"] if r["exam"] == "bands" else r["piece"]

    known = [r for r in V if r["exam"] != "bands"]
    for low, high, name in (
        (1, 1, "1 player"),
        (2, 2, "2 players"),
        (3, 4, "3 or 4 players"),
        (5, 99, "5 or more players"),
    ):
        show("Known pieces, " + name, [r for r in known if low <= n(r) <= high], piece)
    show("Band songs", [r for r in V if r["exam"] == "bands"], piece)
    show("All 278 files", V, piece)
    H = rows("hymn_scores.csv")
    show("Hymn tunes", H, lambda r: r["tune"])
    show("Hymn tunes, 5 or more players", [r for r in H if n(r) > 4], lambda r: r["tune"])
