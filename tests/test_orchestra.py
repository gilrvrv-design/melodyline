"""A melody passed between sections, with all parts equally loud."""

import numpy as np

from melodyline import find_melody
from melodyline.notes import Notes
from melodyline.orchestra import needs_orchestra


def test_a_doubled_tune_changes_section_every_bar():
    tune = [72, 74, 76, 79, 77, 76, 74, 72, 67, 69, 71, 72, 76, 74, 72, 71] * 2
    # Six pairs rotate. The leading pair plays in octaves over half-note chords.
    chord = [48, 52, 55, 60, 64, 48, 52, 55, 43, 48]
    parts = [[] for _ in range(12)]
    for beat, pitch in enumerate(tune):
        lead = 2 * (beat // 4)
        for player, part in enumerate(parts):
            role = (player - lead) % len(parts)
            if role < 2:
                part.append((beat, 0.95, pitch - role * 12, 80))
            elif beat % 2 == 0:
                part.append((beat, 1.9, chord[role - 2], 80))

    found = [parts[p][i] for p, i in find_melody(parts)]
    assert [(t, k % 12) for t, _, k, _ in found] == [(t, k % 12) for t, k in enumerate(tune)]


def test_orchestra_requires_doubling_and_an_uncertain_lead():
    parts = [[(t, 1, 48 + 12 * (p % 2), 80) for t in range(16)] for p in range(12)]
    notes = Notes.of(parts, (4, 4))
    low = np.full(len(notes), 0.2)
    moving = np.arange(4)
    assert needs_orchestra(notes, low, moving)
    assert not needs_orchestra(notes, low, np.array([1, 1, 1, 2]))
    assert not needs_orchestra(notes, np.where(notes.player == 0, 0.9, low), moving)

    separate = [[(t, 1, 48 + p, 80) for t in range(16)] for p in range(12)]
    assert not needs_orchestra(Notes.of(separate, (4, 4)), low, moving)
    small = Notes.of(parts[:6] + [[]] * 6, (4, 4))
    assert not needs_orchestra(small, low[: len(small)], moving)
