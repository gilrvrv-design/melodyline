"""MIDI files in and out."""

import sys

import mido
from test_finder import BASS, TWINKLE

from melodyline import led_of_midi, melody_of_midi, midi_of_melody
from melodyline.__main__ import main

BEAT = 480


def song():
    """ "Twinkle" on one track, its bass on another, and drums, in 100 beats a minute."""
    midi = mido.MidiFile(ticks_per_beat=BEAT)
    midi.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=600_000)]))
    for channel, length, pitches in ((0, 1, TWINKLE), (1, 2, BASS), (9, 1, [38] * 32)):
        track = mido.MidiTrack()
        for p in pitches:
            track.append(mido.Message("note_on", channel=channel, note=p, velocity=80))
            track.append(mido.Message("note_off", channel=channel, note=p, time=length * BEAT))
        midi.tracks.append(track)
    return midi


def test_the_melody_of_a_file_is_found():
    melody = melody_of_midi(song())
    assert [n.pitch for n in melody] == TWINKLE
    assert {(n.track, n.channel) for n in melody} == {(1, 0)}
    assert [n.start for n in melody] == [i * BEAT for i in range(32)]


def test_drums_alone_have_no_melody():
    midi = song()
    del midi.tracks[1:3]
    assert melody_of_midi(midi) == []


def test_a_note_struck_again_ends_there_and_one_without_an_end_is_left_out():
    midi = mido.MidiFile(ticks_per_beat=BEAT)
    strike = [mido.Message("note_on", note=60, velocity=80, time=t) for t in (0, BEAT, BEAT)]
    midi.tracks.append(mido.MidiTrack(strike))
    assert [(n.start, n.end) for n in melody_of_midi(midi)] == [(0, BEAT), (BEAT, 2 * BEAT)]


def test_the_melody_is_written_with_the_song_s_tempo():
    midi = song()
    melody = melody_of_midi(midi)
    alone = midi_of_melody(midi, melody)
    assert [n[:4] for n in melody_of_midi(alone)] == [n[:4] for n in melody]
    assert [m.tempo for m in alone.tracks[0] if m.type == "set_tempo"] == [600_000]


def test_the_command_writes_the_melody(tmp_path, monkeypatch, capsys):
    song().save(tmp_path / "song.mid")
    monkeypatch.setattr(sys, "argv", ["melodyline", str(tmp_path / "song.mid")])
    main()
    assert "32 melody notes" in capsys.readouterr().out
    assert len(melody_of_midi(tmp_path / "song.melody.mid")) == 32


def named_song():
    """A tune, from its ninth bar a line a third above it, and a bass: a track each, named."""
    tune = [60, 62, 64, 65, 67, 65, 64, 62] * 8
    lines = (
        ("Strings", 32, 1, [p + 4 for p in tune[32:]]),
        ("Lead Vocal", 0, 1, tune),
        ("Bass", 0, 4, [36] * (len(tune) // 4)),
    )
    midi = mido.MidiFile(ticks_per_beat=BEAT)
    midi.tracks.append(mido.MidiTrack([mido.MetaMessage("track_name", name="A Song")]))
    for channel, (name, rest, length, pitches) in enumerate(lines):
        track = mido.MidiTrack([mido.MetaMessage("track_name", name=name)])
        for at, p in enumerate(pitches):
            wait = rest * BEAT if at == 0 else 0
            track.append(mido.Message("note_on", channel=channel, note=p, velocity=80, time=wait))
            track.append(mido.Message("note_off", channel=channel, note=p, time=length * BEAT))
        midi.tracks.append(track)
    return midi


def test_a_file_s_named_track_is_a_hint_the_music_bears_out():
    led = led_of_midi(named_song())
    assert led.named == (2, 1) and led.used
    unled = melody_of_midi(named_song())
    assert sum(n.track == 2 for n in led.melody) > sum(n.track == 2 for n in unled)
    assert melody_of_midi(named_song(), names=True) == led.melody


def test_names_are_not_read_unless_asked():
    led = led_of_midi(named_song(), names=False)
    assert led.named is None and not led.used and led.melody == melody_of_midi(named_song())
