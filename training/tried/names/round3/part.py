"""Whether a player's part looks like the melody's, taken whole (``part_chance``).

It judges a part that a track's name says has the melody where the melody found without
the name is not that part's (``find_led``). Learned from the parts of files whose words
tell who sings (training/tried/names/round3).
"""

from __future__ import annotations

import numpy as np

from melodyline.notes import Notes

SURE = 1e-6  # no chance is nearer to 0 or 1 than this before its log odds are taken
# The logistic model: for each clue its mean and spread in the learning parts and its weight.
CLUES = ("log odds", "first", "first or second", "octaves above", "together", "bars", "notes")
MEAN = np.array([-4.016568, 0.109837, 0.219752, 0.187890, 0.371241, 0.533298, -2.878672])
SPREAD = np.array([2.916866, 0.312686, 0.414078, 1.043198, 0.306707, 0.326370, 1.394571])
WEIGHT = np.array([2.751946, 0.431427, 0.266393, 0.111435, -0.631560, 1.499817, 0.337134])
BASE = -5.850654


def part_chance(notes: Notes, chance: np.ndarray, part: np.ndarray) -> float:
    """The chance that the notes ``part`` marks, one player's, are the melody's part:
    from the chance its notes have of being melody notes and its place among the players
    by it, how high it lies, how many of its notes sound together, and how much of the
    piece it plays in."""
    means = np.array([chance[notes.player == p].mean() for p in range(notes.players)])
    mine = chance[part].mean()
    place = 1 + int((means > mine).sum())
    sure = np.clip(chance[part], SURE, 1 - SURE)
    start, end = notes.start[part], notes.end[part]
    by_start = np.argsort(start, kind="stable")
    together = np.mean(start[by_start][1:] < end[by_start][:-1] - SURE) if len(start) > 1 else 0.0
    bars = len(np.unique(start // notes.bar)) / len(np.unique(notes.start // notes.bar))
    clues = np.array(
        [
            np.log(sure / (1 - sure)).mean(),
            place == 1,
            place <= 2,
            (notes.pitch[part].mean() - notes.pitch.mean()) / 12,
            together,
            bars,
            np.log(part.mean()),
        ],
        float,
    )
    return float(1 / (1 + np.exp(-(((clues - MEAN) / SPREAD) @ WEIGHT + BASE))))
