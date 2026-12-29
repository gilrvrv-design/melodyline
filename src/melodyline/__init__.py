"""The melody of a piece, found note by note, whoever plays it: ``find_melody``, and
``melody_of_midi`` for a MIDI file.

A melody passes between players, often inside a bar, so no track of a MIDI file need be the
melody. Each note is judged on its own, in four steps:

1. Clues about it: its line, its player and the other players in the bars around it
   (melodyline.clues), from which trees give the chance that it is the melody's.
2. The same chances read again over the phrases around (melodyline.context), from which
   other trees give a better one. With two players, additional models compare the
   parts and estimate how closely the piece resembles short exchanges (melodyline.duets).
3. With three players or more, the player who carries the melody in each bar
   (melodyline.carrier): their notes are made likelier, the others' less.
   In large ensembles where few notes are sure, extra trees also weigh doubled lines
   (melodyline.orchestra), except for a dominant lead identified as vocal in a band.
4. The line through the notes, one at a time, that has the most evidence for it
   (melodyline.path).

Where one line plays alone for a bar or more, whoever plays it, it is all melody, as it is;
so is music that is one line throughout.
"""

from melodyline.finder import Led, find_led, find_melody
from melodyline.midi import LedNotes, Note, led_of_midi, melody_of_midi, midi_of_melody

__all__ = [
    "Led",
    "LedNotes",
    "Note",
    "find_led",
    "find_melody",
    "led_of_midi",
    "melody_of_midi",
    "midi_of_melody",
]
__version__ = "1.5.0"
