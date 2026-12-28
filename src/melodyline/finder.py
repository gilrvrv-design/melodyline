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
from melodyline.stream import stream_chance
from melodyline.trees import Trees

MISSING = -99.0  # what the first trees were given for a clue that a note does not have


@cache
def _trees() -> tuple[Trees, Trees]:
    with np.load(Path(__file__).with_name("trees.npz")) as kept:
        return Trees.kept(kept, "first"), Trees.kept(kept, "second")


def find_melody(
    players: list[list[tuple[float, float, int, int]]],
    time_signature: tuple[int, int] = (4, 4),
    with_lead: bool = False,
) -> list[tuple[int, int]]:
    """The melody's notes, in time order, as (player, index in that player's notes). Each
    note is (start, duration, pitch, velocity), its times in beats of ``time_signature``.
    ``with_lead`` adds the lead instrument's notes where nobody sings (an introduction, a
    solo between verses), for one player playing everything."""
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
    if notes.players == 2:
        chance = duet_chance(notes, clean, initial, context, chance)
    elif notes.players == 1:
        played = next(p for p in players if p)
        chance = stream_chance(notes, played, clean, initial, context, chance, with_lead)
    else:
        chance = carried(notes, chance, clues)
    melody = {*best_line(notes, chance), *np.flatnonzero(notes.alone).tolist()}
    return [notes.source[i] for i in sorted(melody)]
