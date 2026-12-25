# melodyline

Finds the melody in a MIDI file, note by note.

The melody is the part people sing. In a MIDI file it is often hidden: it moves from one
instrument to another, sometimes in the middle of a bar, and the highest note is not always
part of it. melodyline judges every note by itself and then joins the likeliest ones into
one line.

It is small (300 KB) and runs on an ordinary computer. It needs only numpy and mido.

## Using it

```
pip install git+https://github.com/gilrvrv-design/melodyline
melodyline song.mid
```

This writes `song.melody.mid`, which holds the melody alone.

In Python:

```python
from melodyline import melody_of_midi, midi_of_melody

melody = melody_of_midi("song.mid")  # each note's start, end, pitch, velocity, track, channel
midi_of_melody("song.mid", melody).save("melody.mid")
```

For notes that are not in a MIDI file, `find_melody(players, time_signature)` takes each
player's notes as (start, duration, pitch, velocity), in beats, and says which are the melody.

## How it works

1. **A first look.** Each note gets about 400 numbers, or clues: how it moves from the note
   before, what is played above and below it, what the same player does in the bars around,
   and so on. Boosted decision trees turn them into the chance that the note is melody.
2. **A second look.** Other trees read those chances again over the phrases around the note.
   A note is likelier to be melody when its neighbours are.
3. **The best line.** Likely notes earn points and big leaps lose some. The line with the
   most points, one note at a time, is the melody.

Where one player plays a single line alone for a bar or more, all of it counts as melody.

## How well it does

Measured on 86 songs the model never learned from. "Highest note" is the simple method of
always taking the top note. The score is F1, which counts both missed and extra notes.

| Songs | melodyline | Highest note |
|---|---|---|
| 50 pop songs, two players swapping the melody note by note (bars with a marked melody) | 97% | 77% |
| 6 piano rags | 98% | 89% |
| 30 classical piano pieces | 93% | 83% |

Over all bars, the pop songs score 89%, against 64% for the highest note: many of the extra
notes are in introductions and breaks, where the data marks no melody.

### Limits

- **Songs for a full band are harder.** On 55 band songs with a singer, it scored about 85%.
- In the rags and classical pieces, the right hand's top line was taken as the melody. That
  is a convention, not a musician's marking.
- Swapping the melody between two players was done by the test, not by a composer.
- Drums (channel 10) are ignored, and the first time signature is used for the whole file.
- It reads MIDI, not recordings.

## What it learned from

- [CMU's melody data set](https://www.cs.cmu.edu/~music/data/melody-identification/) of pop
  songs (Z. Jiang and R. B. Dannenberg, SMC 2019; labels CC BY 4.0)
- [POP909](https://github.com/music-x-lab/POP909-Dataset), pop songs arranged for piano
- Folk songs from the corpus of [music21](https://github.com/cuthbertLab/music21), with
  accompaniments made by a program
- Rags and classical piano pieces from the [Mutopia Project](https://www.mutopiaproject.org)

No songs are kept in this repository, only what the model learned. The scripts it was
trained with are in
[Duet](https://github.com/gilrvrv-design/duet/tree/main/experiments/melody), the project it
was made for, where a person and a robot play a song together.

## Working on it

```
pip install -e ".[dev]"
pytest
ruff check . && ruff format --check .
```

## Licence

[MIT](LICENSE), for the code and the trained model. The songs it learned from are not
included and keep their own terms.
