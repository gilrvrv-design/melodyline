"""Prints every figure of Part 2 from the score files beside it: python table.py (needs numpy)"""

import csv
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def show(title, group, unit, weight=lambda r: 1.0):
    """Weighted mean F1, and melodyline's lead with a 95% bootstrap interval over units."""
    first = list(group[0]).index("melodyline")
    names = [k for k in list(group[0])[first:] if all(r[k] for r in group)]
    f1 = {k: np.array([float(r[k]) for r in group]) for k in names}
    w = np.array([weight(r) for r in group])
    units, which = np.unique([unit(r) for r in group], return_inverse=True)
    draws = np.random.default_rng(0).integers(0, len(units), (10000, len(units)))
    size = np.bincount(which, w)
    print(f"\n{title} ({len(group)} rows, {len(units)} units)")
    for k, v in f1.items():
        lead = f1["melodyline"] - v
        means = np.bincount(which, lead * w)[draws].sum(1) / size[draws].sum(1)
        low, high = np.percentile(means, [2.5, 97.5])
        text = f"  {k:28}{(v * w).sum() / w.sum():7.2f}"
        if k != "melodyline":
            mean = (lead * w).sum() / w.sum()
            text += f"   melodyline leads by {mean:6.2f} ({low:.2f} to {high:.2f})"
        print(text)


if __name__ == "__main__":
    themes = rows("classical_scores.csv")
    n = lambda r: int(r["players"])  # noqa: E731
    for title, test in (
        ("Classical themes, 1 player", lambda r: n(r) == 1),
        ("Classical themes, 2 players", lambda r: n(r) == 2),
        ("Classical themes, 3 or more players", lambda r: n(r) > 2),
        ("Classical themes, all", lambda r: True),
    ):
        show(title, [r for r in themes if test(r)], lambda r: r["work"])
    nets = rows("networks.csv")
    for title, start in (
        ("CMU songs", "cmu"),
        ("Orchestral movements", "orchestra"),
        ("Symphony movements (MCTL)", "mctl"),
    ):
        group = [r for r in nets if r["set"].startswith(start)]
        count = {}
        for r in group:
            count[r["movement_or_song"]] = count.get(r["movement_or_song"], 0) + 1
        # each movement counts once, however many excerpts it has
        show(title, group, lambda r: r["work"], lambda r, c=count: 1 / c[r["movement_or_song"]])
    same = np.array([int(r["same_part"]) for r in rows("label_check.csv")])
    draws = same[np.random.default_rng(0).integers(0, len(same), (10000, len(same)))].mean(1)
    low, high = np.percentile(100 * draws, [2.5, 97.5])
    share = f"{100 * same.mean():.1f}% ({low:.1f} to {high:.1f})"
    print(f"\nWords and names point to the same part: {share} of {len(same)} songs")
