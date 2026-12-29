"""The melody found note by note, whoever plays it."""

import itertools

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from melodyline import find_led, find_melody
from melodyline.notes import cheapest

# "Twinkle", a note a beat, and a bass in half notes under it
TWINKLE = [60, 60, 67, 67, 69, 69, 67, 65, 65, 64, 64, 62, 62, 60, 60, 60] * 2
BASS = [48, 52, 53, 52, 50, 48, 47, 48] * 2


def notes(pitches, length=1.0, start=0.0):
    return [(start + i * length, length * 0.9, p, 80) for i, p in enumerate(pitches)]


def pitches(players, signature=(4, 4)):
    return [players[p][i][2] for p, i in find_melody(players, signature)]


@pytest.mark.parametrize("copies", [1, 2, 4])
def test_low_tune_over_held_chords(copies):
    tune = notes([55, 55, 62, 62, 64, 64, 62, 60, 60, 59, 59, 57, 57, 55] * copies)
    chords = [(t, 1.9, p, 80) for t in range(0, len(tune), 2) for p in (43, 47, 50)]
    assert find_melody([tune, chords]) == [(0, i) for i in range(len(tune))]


def test_ode_to_joy_changes_player_and_octave():
    """The second player takes one D in bar four, then the second phrase."""
    phrase = [4, 4, 5, 7, 7, 5, 4, 2, 0, 0, 2, 4]
    piano = [
        (i, 0.910417, 60 + p, v)
        for i, (p, v) in enumerate(
            zip(phrase, [84, 78, 84, 89, 86, 80, 79, 76, 81, 76, 80, 85], strict=True)
        )
    ]
    piano.extend([(12, 1.364583, 64, 83), (14, 1.770833, 62, 79)])
    bass = [
        (60, 68, 1.779167),
        (57, 65, 1.820833),
        (60, 70, 1.779167),
        (55, 67, 1.8),
        (60, 68, 1.860417),
        (55, 65, 1.760417),
        (55, 69, 1.820833),
        (60, 71, 1.8),
    ]
    piano.extend((16 + 2 * i, d, p, v) for i, (p, v, d) in enumerate(bass))
    bottles = [
        (1, 0.8, 72, 51),
        (3, 0.679167, 72, 54),
        (4.5, 0.45, 72, 53),
        (5.5, 0.45, 81, 55),
        (7, 0.65, 79, 51),
        (8, 0.75, 76, 54),
        (10, 0.75, 79, 51),
        (11, 0.739583, 72, 56),
        (12, 0.9, 79, 58),
        (13.5, 0.410417, 74, 74),
        (14.5, 0.410417, 79, 52),
        (15, 0.5, 74, 53),
    ]
    bottles.extend(
        (16 + i, 0.75, 72 + p, v)
        for i, (p, v) in enumerate(
            zip(phrase, [81, 74, 80, 85, 82, 78, 75, 73, 80, 74, 77, 81], strict=True)
        )
    )
    bottles.extend([(28, 1.120833, 74, 78), (29.5, 0.410417, 72, 74), (30, 1.55, 72, 81)])
    assert [p % 12 for p in pitches([piano, bottles])] == phrase + [4, 2, 2] + phrase + [2, 0, 0]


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


def test_a_line_that_plays_alone_for_a_bar_is_all_melody():
    """The low player answers the melody alone, twice; in between it is a bass, and is not."""
    answer = [45, 52, 47, 50]
    high = notes(TWINKLE[:8], start=4.0) + notes(TWINKLE[:8], start=16.0)
    low = notes(answer) + notes(BASS[:4], 2.0, 4.0) + notes(answer, start=12.0)
    low += notes(BASS[:4], 2.0, 16.0)
    assert pitches([low, high]) == answer + TWINKLE[:8] + answer + TWINKLE[:8]


def test_a_bass_note_before_a_line_alone_is_no_part_of_it():
    """The low player's last note leads into the high player's bar alone."""
    high = notes(TWINKLE[:8]) + notes(TWINKLE[8:12], start=9.0)
    low = [*notes(BASS[:4], 2.0), (8.0, 0.9, 40, 80)]
    assert pitches([high, low]) == TWINKLE[:12]


def test_a_bass_held_alone_before_the_melody_is_no_part_of_it():
    held = [(0.0, 4.0, 36, 80), *notes(BASS[:4], 2.0, 4.0)]
    assert pitches([notes(TWINKLE[:8], start=4.0), held]) == TWINKLE[:8]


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


def _three_players():
    """A tune, a line a third above it in the same rhythm, and a bass."""
    tune = [60, 62, 64, 65, 67, 65, 64, 62] * 4
    low = [(float(i), 1.0, p, 80) for i, p in enumerate(tune)]
    high = [(float(i), 1.0, p + 4, 80) for i, p in enumerate(tune)]
    bass = [(float(i), 4.0, 36, 70) for i in range(0, len(tune), 4)]
    return [high, low, bass]


def _joined_later():
    """A tune and a bass; from the third bar a line a third above the tune, in its rhythm."""
    high, low, bass = _three_players()
    return [high[8:], low, bass]


def test_a_hint_the_music_bears_out_is_leaned_towards():
    players = _joined_later()
    plain, led = find_led(players), find_led(players, lead=1)
    assert led.used and led.share >= 0.2
    assert sum(p == 1 for p, _ in led.melody) > sum(p == 1 for p, _ in plain.melody)


def test_a_hint_the_music_does_not_bear_out_is_not_used():
    """The melody found without the hint has none of the bass's notes, and a bass is no
    melody's part."""
    players = _three_players()
    led = find_led(players, lead=2)
    assert not led.used and led.share == 0 and led.melody == find_melody(players)


def test_a_part_that_looks_like_the_melody_s_is_leaned_towards_though_the_melody_missed_it():
    players = _three_players()
    led = find_led(players, lead=1)
    assert led.used and led.share < 0.2
    assert sum(p == 1 for p, _ in led.melody) > sum(p == 1 for p, _ in find_melody(players))


def test_with_two_players_there_is_no_hint():
    high, low, _ = _joined_later()
    led = find_led([high, low], lead=1)
    assert not led.used and led.melody == find_melody([high, low])


def test_the_lead_is_counted_among_the_players_as_given():
    """A player without notes before it does not move it."""
    players = _joined_later()
    moved = find_led([[], *players], lead=2).melody
    assert [(p - 1, i) for p, i in moved] == find_led(players, lead=1).melody


def test_no_player_said_to_lead_changes_nothing():
    players = _three_players()
    assert find_melody(players, lead=None) == find_melody(players)
