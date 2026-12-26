"""The steps from notes to melody (``find_melody``)."""

from __future__ import annotations

from functools import cache
from pathlib import Path

import numpy as np

from melodyline.carrier import carried
from melodyline.clues import note_clues
from melodyline.context import chances_around
from melodyline.notes import Notes
from melodyline.path import best_line
from melodyline.trees import Trees

MISSING = -99.0  # what the first trees were given for a clue that a note does not have


@cache
def _trees() -> tuple[Trees, Trees]:
    with np.load(Path(__file__).with_name("trees.npz")) as kept:
        return Trees.kept(kept, "first"), Trees.kept(kept, "second")


def find_melody(
    players: list[list[tuple[float, float, int, int]]],
    time_signature: tuple[int, int] = (4, 4),
) -> list[tuple[int, int]]:
    """The melody's notes, in time order, as (player, index in that player's notes). Each
    note is (start, duration, pitch, velocity), its times in beats of ``time_signature``."""
    if not any(players):
        return []
    notes = Notes.of(players, time_signature)
    if notes.alone.all():
        return notes.source
    first, second = _trees()
    clues = note_clues(notes)
    chance = first.chance(np.nan_to_num(clues, nan=MISSING))
    chance = carried(notes, second.chance(chances_around(notes, chance)), clues)
    melody = {*best_line(notes, chance), *np.flatnonzero(notes.alone).tolist()}
    return [notes.source[i] for i in sorted(melody)]
