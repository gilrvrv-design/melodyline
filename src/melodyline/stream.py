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

MOST = 0.75  # the weight of the new trees' evidence where the gate is sure of them
MISSING, FAR = -99.0, 1e6  # what the trees were given for a blank and for a number without end
SURE = 1e-4
GRID = 8  # places in a beat that starts are rounded to when the piece is described
SHORTEST = 1 / 32


@cache
def _trees() -> dict[str, Trees]:
    names = ("sung", "led", "sung_again", "led_again", "gate")
    with np.load(Path(__file__).with_name("stream.npz")) as kept:
        return {name: Trees.kept(kept, name) for name in names}


def stream_chance(
    notes: Notes,
    played: list[tuple[float, float, int, int]],
    clean: np.ndarray,
    initial: np.ndarray,
    context: np.ndarray,
    chance: np.ndarray,
    with_lead: bool = False,
) -> np.ndarray:
    """Each note's chance of being the melody's where one player plays them all (``played``,
    the notes as given); with ``with_lead``, of being the melody's or the lead instrument's
    where nobody sings."""
    trees = _trees()
    whole = np.tile(piece(played), (len(notes), 1))
    read = _tidy(np.hstack([whole, clean, initial[:, None], context, chance[:, None]]))
    sung, led = trees["sung"].chance(read), trees["led"].chance(read)
    own = context.shape[1] // 2  # one player: the two halves of what is around are alike
    around = [chances_around(notes, c)[:, :own] for c in (sung, led)]
    again = _tidy(np.hstack([read, sung[:, None], led[:, None], *around]))
    new = trees["led_again" if with_lead else "sung_again"].chance(again)
    trust = MOST * trees["gate"].chance(_summed(whole[0], chance, sung)[None])[0]
    return 1 / (1 + np.exp(-(trust * _evidence(new) + (1 - trust) * _evidence(chance))))


def piece(played: list[tuple[float, float, int, int]]) -> np.ndarray:
    """Twelve numbers that describe a whole piece: how thick, wide and high it is, how the
    top line moves, how even its note lengths are."""
    start, dur, pitch = (np.array(played, float)[:, i] for i in range(3))
    _, at, together = np.unique(np.round(start * GRID), return_inverse=True, return_counts=True)
    top = np.full(len(together), -1.0)
    np.maximum.at(top, at, pitch)
    low = np.full(len(together), 999.0)
    np.minimum.at(low, at, pitch)
    span = max(start.max() - start.min(), 1.0)
    step = np.abs(np.diff(top))
    return np.array(
        [
            len(start) / span,
            len(together) / span,
            together.mean(),
            (together > 1).mean(),
            (together > 2).mean(),
            np.percentile(pitch, 95) - np.percentile(pitch, 5),
            np.median(pitch),
            np.median(top),
            (top - low).mean(),
            (step <= 2).mean() if len(step) else 0.0,
            np.std(np.log2(np.maximum(dur, SHORTEST))),
            np.median(dur),
        ],
        np.float32,
    )


def _summed(whole: np.ndarray, old: np.ndarray, new: np.ndarray) -> np.ndarray:
    """What the gate reads of a piece: its twelve numbers and six on the two sets of chances."""
    apart, sure = np.abs(old - new).mean(), (np.abs(old - 0.5) > 0.4).mean()
    return np.r_[whole, old.mean(), old.std(), new.mean(), new.std(), apart, sure]


def _tidy(rows: np.ndarray) -> np.ndarray:
    return np.nan_to_num(rows.astype(np.float32), nan=MISSING, posinf=FAR, neginf=-FAR)


def _evidence(chance: np.ndarray) -> np.ndarray:
    chance = np.clip(chance, SURE, 1 - SURE)
    return np.log(chance / (1 - chance))
