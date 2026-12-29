"""The steps from notes to melody (``find_melody``)."""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import NamedTuple

import numpy as np

from melodyline.carrier import carried
from melodyline.clues import note_clues
from melodyline.context import chances_around
from melodyline.duets import duet_chance
from melodyline.notes import Notes
from melodyline.part import part_chance
from melodyline.path import best_line
from melodyline.trees import Trees

MISSING = -99.0  # what the first trees were given for a clue that a note does not have
LEAD = 4.0  # log odds added to the notes of a player said to lead, as by a track's name
CHECK = 0.2  # a hint is used if this share of the melody found without it is that player's
PART = 0.3  # or if the player's part, taken whole, has this chance of being the melody's
LED_PLAYERS = 3  # a hint is taken from this many players
SURE = 1e-6  # no chance is nearer to 0 or 1 than this before its log odds are taken


@cache
def _trees() -> tuple[Trees, Trees]:
    with np.load(Path(__file__).with_name("trees.npz")) as kept:
        return Trees.kept(kept, "first"), Trees.kept(kept, "second")


class Led(NamedTuple):
    """A melody found with a player said to lead (``find_led``)."""

    melody: list[tuple[int, int]]
    used: bool  # whether the hint was used: it is not where the music does not bear it out
    share: float  # of the melody found without the hint, the share in the said player's notes


def find_melody(
    players: list[list[tuple[float, float, int, int]]],
    time_signature: tuple[int, int] = (4, 4),
    lead: int | None = None,
) -> list[tuple[int, int]]:
    """The melody's notes, in time order, as (player, index in that player's notes). Each
    note is (start, duration, pitch, velocity), its times in beats of ``time_signature``.
    ``lead``: a player said to have the melody, as by a track's name (``find_led``)."""
    return find_led(players, time_signature, lead).melody


def find_led(
    players: list[list[tuple[float, float, int, int]]],
    time_signature: tuple[int, int] = (4, 4),
    lead: int | None = None,
) -> Led:
    """``find_melody``, and what became of the hint. The melody is found without ``lead``
    first. The music bears the hint out if ``CHECK`` of that melody's notes or more are
    that player's, or if the player's part, taken whole, looks like the melody's
    (``part_chance`` of ``PART`` or more); then the melody is found again leaning towards
    that player (``LEAD``). With fewer than ``LED_PLAYERS`` players there is no hint:
    nothing was measured there."""
    if not any(players):
        return Led([], False, 0.0)
    notes = Notes.of(players, time_signature)
    if notes.alone.all():
        return Led(notes.source, False, 0.0)
    first, second = _trees()
    clues = note_clues(notes)
    clean = np.nan_to_num(clues, nan=MISSING)
    initial = first.chance(clean)
    context = chances_around(notes, initial)
    chance = second.chance(context)
    if notes.players == 2:
        melody = _line(notes, duet_chance(notes, clean, initial, context, chance))
        return Led(melody, False, 0.0)
    melody = _line(notes, carried(notes, chance, clues))
    if lead is None or notes.players < LED_PLAYERS:
        return Led(melody, False, 0.0)
    led = np.array([player == lead for player, _ in notes.source])
    if not led.any():
        return Led(melody, False, 0.0)
    share = sum(player == lead for player, _ in melody) / len(melody)
    if share < CHECK and part_chance(notes, chance, led) < PART:
        return Led(melody, False, share)
    return Led(_line(notes, carried(notes, _leaning(chance, led), clues)), True, share)


def _line(notes: Notes, chance: np.ndarray) -> list[tuple[int, int]]:
    """The melody through notes of these chances, with every line that plays alone."""
    melody = {*best_line(notes, chance), *np.flatnonzero(notes.alone).tolist()}
    return [notes.source[i] for i in sorted(melody)]


def _leaning(chance: np.ndarray, led: np.ndarray) -> np.ndarray:
    """The chances with ``LEAD`` added to the log odds of the notes that ``led`` marks."""
    chance = np.clip(chance, SURE, 1 - SURE)
    return 1 / (1 + np.exp(-(np.log(chance / (1 - chance)) + LEAD * led)))
