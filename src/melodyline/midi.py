"""MIDI files in (``melody_of_midi``) and out (``midi_of_melody``)."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

import mido

from melodyline.finder import find_led
from melodyline.names import Part, named_player

DRUMS = 9  # the channel drums are on; they have no melody
PIANO = 0  # the program a melody is written with


class Note(NamedTuple):
    """A note of a MIDI file, its times in ticks."""

    start: int
    end: int
    pitch: int
    velocity: int
    track: int
    channel: int


def melody_of_midi(midi: mido.MidiFile | str | Path, names: bool = False) -> list[Note]:
    """The melody's notes, in time order. Each channel of each track is a player; the file's
    first time signature is taken for all of it. With ``names``, a track named as the
    melody or the voice is a hint (``led_of_midi``)."""
    return led_of_midi(midi, names).melody


class LedNotes(NamedTuple):
    """A file's melody and what its track names had to say (``led_of_midi``)."""

    melody: list[Note]
    named: tuple[int, int] | None  # the (track, channel) named as the melody, if one is
    used: bool  # whether that hint was used: not where the music does not bear it out


def led_of_midi(midi: mido.MidiFile | str | Path, names: bool = True) -> LedNotes:
    """``melody_of_midi``, with the part the track names say has the melody
    (melodyline.names) and whether the melody was found leaning towards it
    (``find_led``)."""
    midi = _opened(midi)
    players: dict[tuple[int, int], list[Note]] = defaultdict(list)
    for note in _notes(midi):
        if note.channel != DRUMS:
            players[note.track, note.channel].append(note)
    beats, unit = _time_signature(midi)
    beat = midi.ticks_per_beat * 4 / unit
    parts = list(players.values())
    called = _track_names(midi)
    lead = None
    if names:
        lead = named_player(
            [Part(t, c, called.get(t, ""), len(part)) for (t, c), part in players.items()]
        )

    def in_beats(n: Note) -> tuple[float, float, int, int]:
        return n.start / beat, (n.end - n.start) / beat, n.pitch, n.velocity

    found = find_led([[in_beats(n) for n in part] for part in parts], (beats, unit), lead)
    named = None if lead is None else list(players)[lead]
    return LedNotes([parts[player][i] for player, i in found.melody], named, found.used)


def _track_names(midi: mido.MidiFile) -> dict[int, str]:
    """Each named track's first name."""
    called: dict[int, str] = {}
    for number, track in enumerate(midi.tracks):
        for message in track:
            if message.type == "track_name":
                called.setdefault(number, message.name)
    return called


def midi_of_melody(midi: mido.MidiFile | str | Path, melody: list[Note]) -> mido.MidiFile:
    """A MIDI file of ``melody`` alone, with the tempo and time signatures of the ``midi`` it
    was found in."""
    midi = _opened(midi)
    kept = [
        (at, 0, message)
        for track in midi.tracks
        for at, message in _timed(track)
        if message.type in ("set_tempo", "time_signature", "key_signature")
    ]
    kept.append((0, 1, mido.Message("program_change", program=PIANO)))
    for n in melody:
        kept.append((n.start, 3, mido.Message("note_on", note=n.pitch, velocity=n.velocity)))
        kept.append((n.end, 2, mido.Message("note_off", note=n.pitch)))
    track = mido.MidiTrack([mido.MetaMessage("track_name", name="Melody")])
    now = 0
    for at, _, message in sorted(kept, key=lambda k: k[:2]):
        track.append(message.copy(time=at - now))
        now = at
    out = mido.MidiFile(type=0, ticks_per_beat=midi.ticks_per_beat)
    out.tracks.append(track)
    return out


def _opened(midi: mido.MidiFile | str | Path) -> mido.MidiFile:
    return midi if isinstance(midi, mido.MidiFile) else mido.MidiFile(midi, clip=True)


def _timed(track: mido.MidiTrack):
    at = 0
    for message in track:
        at += message.time
        yield at, message


def _time_signature(midi: mido.MidiFile) -> tuple[int, int]:
    signs = [
        (at, message.numerator, message.denominator)
        for track in midi.tracks
        for at, message in _timed(track)
        if message.type == "time_signature"
    ]
    return min(signs, key=lambda s: s[0])[1:] if signs else (4, 4)


def _notes(midi: mido.MidiFile) -> list[Note]:
    """Every note, by start. One struck again while it sounds ends there."""
    notes = []
    for number, track in enumerate(midi.tracks):
        sounding: dict[tuple[int, int], tuple[int, int]] = {}
        for at, message in _timed(track):
            if message.type not in ("note_on", "note_off"):
                continue
            key = message.channel, message.note
            if key in sounding:
                start, velocity = sounding.pop(key)
                end = max(at, start + 1)
                notes.append(Note(start, end, message.note, velocity, number, message.channel))
            if message.type == "note_on" and message.velocity:
                sounding[key] = at, message.velocity
    return sorted(notes, key=lambda n: (n.start, -n.pitch))
