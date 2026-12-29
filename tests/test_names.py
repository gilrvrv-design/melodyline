"""Which player a file's track names say has the melody (melodyline.names)."""

import pytest

from melodyline.names import Part, named_player, says_melody


def parts(*names, notes=64):
    """A part a track, named in turn, after a first track for the song's title."""
    return [Part(track + 1, track, name, notes) for track, name in enumerate(names)]


@pytest.mark.parametrize(
    "name",
    ["Melody", "MELODIE", "Lead Vocal", "vocals", "Vox", "Canto", "Kurt -Vocals-", "Lead Voice"],
)
def test_a_name_of_the_melody_or_the_voice_says_so(name):
    assert says_melody(name)


@pytest.mark.parametrize(
    "name",
    ["Piano", "", "Backing Vocals", "Choir", "Voice Oohs", "synth  voice", "Lead 6 (voice)"],
)
def test_other_names_do_not(name):
    assert not says_melody(name)


def test_the_one_part_so_named_is_the_named_player():
    assert named_player(parts("Strings", "Lead Vocal", "Bass")) == 1


def test_two_parts_so_named_name_neither():
    assert named_player(parts("Vocals", "Melody", "Bass")) is None


def test_no_part_so_named_names_none():
    assert named_player(parts("Strings", "Piano", "Bass")) is None


def test_a_named_part_of_few_notes_is_not_it():
    named = [Part(1, 0, "Piano", 64), Part(2, 1, "Vocals", 59), Part(3, 2, "Bass", 64)]
    assert named_player(named) is None


def test_the_first_track_s_name_is_the_song_s_title():
    titled = [Part(0, 0, "Unchained Melody", 64), Part(1, 1, "Piano", 64), Part(2, 2, "Bass", 64)]
    assert named_player(titled) is None


def test_a_track_of_two_parts_names_neither():
    shared = [Part(1, 0, "Vocals", 64), Part(1, 1, "Vocals", 64), Part(2, 2, "Bass", 64)]
    assert named_player(shared) is None


def test_every_general_midi_instrument_is_known():
    from melodyline.names import _INSTRUMENTS

    assert len(_INSTRUMENTS) == 128
