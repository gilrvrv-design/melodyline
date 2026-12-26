"""The player who carries the melody, bar by bar."""

import numpy as np

from melodyline.carrier import CHANGE, _carriers, carried
from melodyline.notes import Notes


def a_note_a_beat(players, bars):
    """``players`` of them, each with a note on every beat of ``bars`` bars."""
    parts = [[(float(b), 0.9, 60 + 5 * p, 80) for b in range(4 * bars)] for p in range(players)]
    return Notes.of(parts, (4, 4))


def test_the_carrier_is_the_player_with_the_most_evidence():
    evidence = np.array([[2.0, 0.0, -1.0]] * 4 + [[0.0, 2.0, -1.0]] * 4)
    assert _carriers(evidence).tolist() == [0] * 4 + [1] * 4


def test_the_melody_does_not_change_hands_for_one_bar():
    evidence = np.array([[2.0, 0.0, -1.0]] * 6)
    # another player leads there, by less than the two changes cost
    evidence[3] = [1.0, 1.0 + CHANGE, -1.0]
    assert _carriers(evidence).tolist() == [0] * 6


def test_the_notes_of_the_carrier_are_raised_and_the_others_lowered():
    notes = a_note_a_beat(3, 2)
    chance = np.where(notes.player == 1, 0.6, 0.4)
    after = carried(notes, chance)
    assert (after[notes.player == 1] > 0.6).all()
    assert (after[notes.player != 1] < 0.4).all()


def test_two_players_are_left_as_they_were():
    notes = a_note_a_beat(2, 2)
    chance = np.where(notes.player == 1, 0.6, 0.4)
    assert carried(notes, chance) is chance


def test_where_the_carrier_is_silent_the_others_are_as_they_were():
    """Another player takes the melody for a bar: too short to change hands, yet not lowered."""
    parts = [[(float(b), 0.9, 60 + 5 * p, 80) for b in range(16)] for p in range(3)]
    parts[1] = [n for n in parts[1] if not 8 <= n[0] < 12]
    notes = Notes.of(parts, (4, 4))
    chance = np.where(notes.player == 1, 0.8, 0.4)
    after = carried(notes, chance)
    third_bar = (notes.start >= 8) & (notes.start < 12)
    assert np.allclose(after[third_bar], 0.4)
    assert (after[~third_bar & (notes.player != 1)] < 0.4).all()
