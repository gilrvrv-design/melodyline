"""Which player a MIDI file's track names say has the melody (``named_player``).

A name is a hint for ``find_led``, which checks it against the music. Learning the rule
from files whose words tell who sings gave the same words as this list and no better a
rule (training/tried/names/round2), so the list stays; what it cannot tell, the check does.
"""

from __future__ import annotations

import re
from collections import Counter
from typing import NamedTuple

# A name that says its track has the melody, and what in a name says it does not (backing
# voices, a choir): the rule the training files were labelled by.
SAYS = re.compile(
    r"\b(melod(y|ie|ia)|vocals?|voice|vox|voc|sing(er|ing)|lead ?(voc|vox|sing)\w*"
    r"|canto|voz|gesang|chant|lyrics?|words)\b",
    re.IGNORECASE,
)
SAYS_NOT = re.compile(
    r"back|bkg|harm|choir|chorus|2nd|second|voices|oohs?|aahs?|bg|b\.? ?v", re.IGNORECASE
)
NAMED_NOTES = 60  # a named part with fewer notes is no hint
TITLE_TRACK = 0  # a file's first track is named after the song ("Unchained Melody")
# General MIDI's 128 instruments: a track named exactly as one of them is that instrument
# ("Synth Voice", "Lead 6 (voice)"), whatever word is in the name
INSTRUMENTS = """Acoustic Grand Piano|Bright Acoustic Piano|Electric Grand Piano|Honky-tonk Piano
|Electric Piano 1|Electric Piano 2|Harpsichord|Clavi|Celesta|Glockenspiel|Music Box|Vibraphone
|Marimba|Xylophone|Tubular Bells|Dulcimer|Drawbar Organ|Percussive Organ|Rock Organ|Church Organ
|Reed Organ|Accordion|Harmonica|Tango Accordion|Acoustic Guitar (nylon)|Acoustic Guitar (steel)
|Electric Guitar (jazz)|Electric Guitar (clean)|Electric Guitar (muted)|Overdriven Guitar
|Distortion Guitar|Guitar harmonics|Acoustic Bass|Electric Bass (finger)|Electric Bass (pick)
|Fretless Bass|Slap Bass 1|Slap Bass 2|Synth Bass 1|Synth Bass 2|Violin|Viola|Cello|Contrabass
|Tremolo Strings|Pizzicato Strings|Orchestral Harp|Timpani|String Ensemble 1|String Ensemble 2
|SynthStrings 1|SynthStrings 2|Choir Aahs|Voice Oohs|Synth Voice|Orchestra Hit|Trumpet|Trombone
|Tuba|Muted Trumpet|French Horn|Brass Section|SynthBrass 1|SynthBrass 2|Soprano Sax|Alto Sax
|Tenor Sax|Baritone Sax|Oboe|English Horn|Bassoon|Clarinet|Piccolo|Flute|Recorder|Pan Flute
|Blown Bottle|Shakuhachi|Whistle|Ocarina|Lead 1 (square)|Lead 2 (sawtooth)|Lead 3 (calliope)
|Lead 4 (chiff)|Lead 5 (charang)|Lead 6 (voice)|Lead 7 (fifths)|Lead 8 (bass + lead)
|Pad 1 (new age)|Pad 2 (warm)|Pad 3 (polysynth)|Pad 4 (choir)|Pad 5 (bowed)|Pad 6 (metallic)
|Pad 7 (halo)|Pad 8 (sweep)|FX 1 (rain)|FX 2 (soundtrack)|FX 3 (crystal)|FX 4 (atmosphere)
|FX 5 (brightness)|FX 6 (goblins)|FX 7 (echoes)|FX 8 (sci-fi)|Sitar|Banjo|Shamisen|Koto|Kalimba
|Bag pipe|Fiddle|Shanai|Tinkle Bell|Agogo|Steel Drums|Woodblock|Taiko Drum|Melodic Tom|Synth Drum
|Reverse Cymbal|Guitar Fret Noise|Breath Noise|Seashore|Bird Tweet|Telephone Ring|Helicopter
|Applause|Gunshot"""


def _plain(name: str) -> str:
    """A name in small letters, its spaces one each."""
    return " ".join(name.lower().split())


_INSTRUMENTS = frozenset(_plain(name) for name in INSTRUMENTS.split("|"))


class Part(NamedTuple):
    """A player of a MIDI file: a channel of a track, with the track's name."""

    track: int
    channel: int
    name: str
    notes: int  # how many it plays


def named_player(parts: list[Part]) -> int | None:
    """Which of ``parts`` its track's name says has the melody ("Melody", "Lead Vocal"),
    where exactly one is so named; else None. A name counts if its part has
    ``NAMED_NOTES`` notes or more, its track holds no other part, and it is not the
    song's title or an instrument's name."""
    together = Counter(part.track for part in parts)
    said = [
        at
        for at, part in enumerate(parts)
        if part.track != TITLE_TRACK
        and together[part.track] == 1
        and part.notes >= NAMED_NOTES
        and says_melody(part.name)
    ]
    return said[0] if len(said) == 1 else None


def says_melody(name: str) -> bool:
    """Whether a track of this name is said to have the melody."""
    told = bool(SAYS.search(name)) and not SAYS_NOT.search(name)
    return told and _plain(name) not in _INSTRUMENTS
