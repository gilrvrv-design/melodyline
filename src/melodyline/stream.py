"""One player playing everything (``stream_chance``): a piano arrangement, or a file whose
instruments were written as one. Who plays what, the strongest clue, is missing there, so
further trees read the first chances again: once note by note, once in the music around."""

from __future__ import annotations

from functools import cache
from pathlib import Path

import numpy as np

from melodyline.context import chances_around
from melodyline.notes import Notes
from melodyline.trees import Trees

NEW = 0.6  # the weight of the new trees' evidence beside the earlier trees'
MISSING, FAR = -99.0, 1e6  # what the trees were given for a blank and for a number without end
SURE = 1e-4


@cache
def _trees() -> dict[str, Trees]:
    with np.load(Path(__file__).with_name("stream.npz")) as kept:
        return {name: Trees.kept(kept, name) for name in ("sung", "led", "sung_again", "led_again")}


def stream_chance(
    notes: Notes,
    clean: np.ndarray,
    initial: np.ndarray,
    context: np.ndarray,
    chance: np.ndarray,
    with_lead: bool = False,
) -> np.ndarray:
    """Each note's chance of being the melody's where one player plays them all; with
    ``with_lead``, of being the melody's or the lead instrument's where nobody sings."""
    trees = _trees()
    read = _tidy(np.hstack([clean, initial[:, None], context, chance[:, None]]))
    sung, led = trees["sung"].chance(read), trees["led"].chance(read)
    own = context.shape[1] // 2  # one player: the two halves of what is around are alike
    around = [chances_around(notes, c)[:, :own] for c in (sung, led)]
    again = _tidy(np.hstack([read, sung[:, None], led[:, None], *around]))
    new = trees["led_again" if with_lead else "sung_again"].chance(again)
    return 1 / (1 + np.exp(-(NEW * _evidence(new) + (1 - NEW) * _evidence(chance))))


def _tidy(rows: np.ndarray) -> np.ndarray:
    return np.nan_to_num(rows.astype(np.float32), nan=MISSING, posinf=FAR, neginf=-FAR)


def _evidence(chance: np.ndarray) -> np.ndarray:
    chance = np.clip(chance, SURE, 1 - SURE)
    return np.log(chance / (1 - chance))
