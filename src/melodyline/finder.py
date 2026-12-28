"""The steps from notes to melody (``find_melody``)."""

from __future__ import annotations

from functools import cache
from pathlib import Path

import numpy as np

from melodyline.carrier import carried
from melodyline.clues import note_clues
from melodyline.context import chances_around
from melodyline.duets import duet_chance
from melodyline.notes import Notes
from melodyline.path import best_line
from melodyline.trees import Trees

MISSING = -99.0  # what the first trees were given for a clue that a note does not have
LEAD = 4.0  # log odds added to the notes of a player said to lead, as by a track's name


@cache
def _trees() -> tuple[Trees, Trees]:
    with np.load(Path(__file__).with_name("trees.npz")) as kept:
        return Trees.kept(kept, "first"), Trees.kept(kept, "second")


def find_melody(
    players: list[list[tuple[float, float, int, int]]],
    time_signature: tuple[int, int] = (4, 4),
    lead: int | None = None,
) -> list[tuple[int, int]]:
    """The melody's notes, in time order, as (player, index in that player's notes). Each
    note is (start, duration, pitch, velocity), its times in beats of ``time_signature``.
    ``lead``: a player said to have the melody, as by a track's name; a hint, not an order."""
    if not any(players):
        return []
    notes = Notes.of(players, time_signature)
    if notes.alone.all():
        return notes.source
    first, second = _trees()
    clues = note_clues(notes)
    clean = np.nan_to_num(clues, nan=MISSING)
    initial = first.chance(clean)
    context = chances_around(notes, initial)
    chance = second.chance(context)
    if lead is not None:
        chance = _leaning(chance, notes.player == lead)
    if notes.players == 2:
        chance = duet_chance(notes, clean, initial, context, chance)
    else:
        chance = carried(notes, chance, clues)
    melody = {*best_line(notes, chance), *np.flatnonzero(notes.alone).tolist()}
    return [notes.source[i] for i in sorted(melody)]


def _leaning(chance: np.ndarray, led: np.ndarray) -> np.ndarray:
    """The chances with ``LEAD`` added to the log odds of the notes that ``led`` marks."""
    chance = np.clip(chance, 1e-6, 1 - 1e-6)
    return 1 / (1 + np.exp(-(np.log(chance / (1 - chance)) + LEAD * led)))
