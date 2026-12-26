"""Properties of the ensemble models and their dispatch."""

import numpy as np
import pytest

from melodyline import find_melody
from melodyline.duets import _texture
from melodyline.notes import Notes
from melodyline.vocal import vocal_lead


def score():
    # A short melody in triple time and a lower player on held intervals.
    high = [
        (float(i), 0.85, k, 82)
        for i, k in enumerate((67, 69, 71, 74, 71, 69, 67, 66, 62, 64, 66, 67))
    ]
    low = [(float(i), 2.85, k, 60) for i in range(0, 12, 3) for k in (43, 50)]
    return [high, low]


@pytest.mark.parametrize("change", [-5, 0, 5])
def test_either_player_can_lead(change):
    hi, lo = [[(t, d, k + change, v) for t, d, k, v in p] for p in score()]
    assert find_melody([hi, lo], (3, 4)) == [(0, i) for i in range(len(hi))]
    assert find_melody([lo, [], hi], (3, 4)) == [(2, i) for i in range(len(hi))]


def test_piece_selector_ignores_key_and_part_order():
    a = Notes.of(score(), (3, 4))
    b = Notes.of([[(t, d, k + 4, v) for t, d, k, v in p] for p in score()[::-1]], (3, 4))
    np.testing.assert_allclose(_texture(a), _texture(b))


def test_vocal_lead_requires_dominance_and_both_estimates(monkeypatch):
    notes = Notes.of(score(), (3, 4))

    def votes(ensemble, lead):
        return np.r_[ensemble, np.zeros(16)], np.r_[lead, np.zeros(24)]

    for a, b in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
        monkeypatch.setattr("melodyline.vocal._weights", lambda a=a, b=b: votes(a, b))
        assert not vocal_lead(notes, np.array([0, 1, 0]))
        assert vocal_lead(notes, np.array([0, 1, 0, 0])) == (a > 0 and b > 0)
