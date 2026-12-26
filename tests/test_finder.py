"""The melody found note by note, whoever plays it."""

import itertools

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from melodyline import find_melody
from melodyline.notes import cheapest

# "Twinkle", a note a beat, and a bass in half notes under it
TWINKLE = [60, 60, 67, 67, 69, 69, 67, 65, 65, 64, 64, 62, 62, 60, 60, 60] * 2
BASS = [48, 52, 53, 52, 50, 48, 47, 48] * 2


# what the model that learned from bands and orchestras gets wrong: in a piece of a few
# bars, a bass whose notes differ in length looks like a melody to it
A_FEW_BARS = pytest.mark.xfail(strict=True, reason="a bass of uneven notes in a few bars")


def notes(pitches, length=1.0, start=0.0):
    return [(start + i * length, length * 0.9, p, 80) for i, p in enumerate(pitches)]


def pitches(players, signature=(4, 4)):
    return [players[p][i][2] for p, i in find_melody(players, signature)]


def test_a_melody_over_a_bass_is_found():
    """Even one unlike what was learned from: note after note, without a pause."""
    assert pitches([notes(TWINKLE), notes(BASS, 2.0)]) == TWINKLE
    assert pitches([notes(BASS, 2.0), notes(TWINKLE)]) == TWINKLE  # whoever comes first


def test_a_melody_passed_between_the_players_is_followed():
    """The players change places every two bars; the melody is the same."""
    phrases = [[60, 60, 67, 67, 69, 69, 67], [65, 65, 64, 64, 62, 62, 60]] * 3
    melody = [n for i, phrase in enumerate(phrases) for n in notes(phrase, start=8.0 * i)]
    bass = notes(BASS + BASS[:8], 2.0)
    here = [n for n in melody if n[0] % 16 < 8] + [n for n in bass if n[0] % 16 >= 8]
    there = [n for n in melody if n[0] % 16 >= 8] + [n for n in bass if n[0] % 16 < 8]
    players = [sorted(here), sorted(there)]
    found = {players[p][i] for p, i in find_melody(players, (4, 4))}
    assert len(found & set(melody)) >= 0.9 * len(melody)
    assert len(found & set(bass)) <= 0.1 * len(melody)


def test_music_of_one_note_at_a_time_is_all_melody():
    """A recording's transcription: even notes no melody would have, as nothing else is there."""
    odd = [60, 84, 61, 30, 90, 45, 60, 61] * 4
    assert pitches([notes(odd)]) == odd


@A_FEW_BARS
def test_a_line_that_plays_alone_for_a_bar_is_all_melody():
    """The low player answers the melody alone, twice; in between it is a bass, and is not."""
    answer = [45, 52, 47, 50]
    high = notes(TWINKLE[:8], start=4.0) + notes(TWINKLE[:8], start=16.0)
    low = notes(answer) + notes(BASS[:4], 2.0, 4.0) + notes(answer, start=12.0)
    low += notes(BASS[:4], 2.0, 16.0)
    assert pitches([low, high]) == answer + TWINKLE[:8] + answer + TWINKLE[:8]


@A_FEW_BARS
def test_a_bass_note_before_a_line_alone_is_no_part_of_it():
    """The low player's last note leads into the high player's bar alone."""
    high = notes(TWINKLE[:8]) + notes(TWINKLE[8:12], start=9.0)
    low = [*notes(BASS[:4], 2.0), (8.0, 0.9, 40, 80)]
    assert pitches([high, low]) == TWINKLE[:12]


@A_FEW_BARS
def test_a_bass_held_alone_before_the_melody_is_no_part_of_it():
    held = [(0.0, 4.0, 36, 80), *notes(BASS[:4], 2.0, 4.0)]
    assert pitches([notes(TWINKLE[:8], start=4.0), held]) == TWINKLE[:8]


@A_FEW_BARS
def test_two_long_notes_alone_are_a_line():
    answer = [(8.0, 2.0, 55, 80), (10.0, 2.0, 57, 80)]
    high = notes(TWINKLE[:8]) + notes(TWINKLE[8:16], start=12.0)
    low = notes(BASS[:4], 2.0) + answer + notes(BASS[4:8], 2.0, 12.0)
    assert [p for p in pitches([high, low]) if p < 60] == [55, 57]


def test_one_doubled_note_does_not_hide_a_line():
    """A transcription's stray second note leaves the bars around it the melody's."""
    line = notes([60, 84, 61, 30, 90, 45, 60, 61] * 4)
    found = pitches([[*line, (17.0, 0.9, 33, 80)]])
    assert found[:16] == [n[2] for n in line[:16]] and found[-14:] == [n[2] for n in line[-14:]]


def test_a_player_without_notes_is_no_player():
    assert pitches([[], notes(TWINKLE), notes(BASS, 2.0)]) == TWINKLE
    assert find_melody([[], notes(TWINKLE)], (4, 4))[0] == (1, 0)


def test_no_notes_have_no_melody():
    assert find_melody([]) == find_melody([[], []]) == []


@given(
    st.integers(1, 4).flatmap(
        lambda rows: st.lists(
            st.lists(st.integers(0, 20), min_size=5, max_size=5), min_size=rows, max_size=rows
        )
    )
)
def test_the_cheapest_columns_are_the_cheapest_there_are(cost):
    chosen = cheapest(cost)
    assert len(set(chosen)) == len(cost)
    least = min(
        sum(row[c] for row, c in zip(cost, columns, strict=True))
        for columns in itertools.permutations(range(5), len(cost))
    )
    assert sum(row[c] for row, c in zip(cost, chosen, strict=True)) == least


note = st.tuples(
    st.integers(0, 60).map(lambda t: t / 4), st.sampled_from([0.25, 0.5, 1.0, 3.0]),
    st.integers(21, 108), st.integers(1, 127),
)  # fmt: skip


@settings(deadline=None)  # the first piece reads the trees
@given(
    st.lists(st.lists(note, max_size=12), min_size=1, max_size=3).filter(any),
    st.sampled_from([(4, 4), (3, 4), (3, 8), (6, 8), (12, 8), (2, 2)]),
)
def test_any_notes_have_a_melody_one_note_at_a_time(players, signature):
    found = find_melody(players, signature)
    starts = [players[p][i][0] for p, i in found]
    assert found and len(set(found)) == len(found)
    assert np.all(np.diff(starts) > 0)
