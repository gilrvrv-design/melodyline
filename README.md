# melodyline

Finds the melody in a MIDI file, note by note.

The melody is the part people sing. In a MIDI file it is often hidden: it moves from one
instrument to another, sometimes in the middle of a bar, and the highest note is not always
part of it. melodyline judges every note by itself and then joins the likeliest ones into
one line.

It is small (1.5 MB) and runs on an ordinary computer. It needs only numpy and mido.

## Why the melody matters

A MIDI file says which notes each instrument plays, but not which of them are the song.
Much of what people want to do with a song starts from its melody:

- **Playing it.** A simple instrument such as a music box, a beginner or a robot can play
  one line, not a whole band. melodyline was made for [Duet](https://github.com/gilrvrv-design/duet), where
  a person plays the melody on a piano and a robot answers on a xylophone of bottles.
- **Arranging it.** A lead sheet, an easy piano version or a part for another instrument
  is the melody with new chords under it.
- **Finding it.** Searching by humming, or telling that two files are the same song, compares
  melodies, not whole files.
- **Teaching machines.** Programs that learn to write or accompany music learn from
  melodies that someone has marked; few files come with that marking.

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
3. **Who carries it.** With three players or more, one of them carries the melody in each
   bar, and it seldom changes hands. This step follows Jiang and Dannenberg's paper
   ([references](#references)).
   That player's notes become likelier and the others' less. With at least 12 active
   parts, frequent doubling and few notes that are surely melody, additional trees look
   for instruments playing a line together, including in different octaves. Where one
   part leads throughout and both it and the arrangement look like a band with a singer,
   the regular carrier is kept. This happens automatically.
4. **The best line.** Likely notes earn points and big leaps lose some. The line with the
   most points, one note at a time, is the melody.

Where one player plays a single line alone for a bar or more, all of it counts as melody.

## How well it does

These MIDI files were gathered for earlier releases and reused to test changes.
"Highest note" is the simple method of always taking the top note. The score is
the mean F1 across files. Each score counts missed and extra notes.

Well-known pieces whose melody is known, in every version found (two separate sets, 157
versions of 51 pieces):

| Players in the file | Versions | melodyline | Highest note |
|---|---|---|---|
| 1 | 29 | 92.71% | 91.04% |
| 2 | 18 | 95.40% | 87.73% |
| 3 or 4 | 23 | 93.33% | 67.69% |
| 5 or more | 87 | 86.51% | 56.68% |

For songs with a band and singer, the model averaged 94.01% on 121 files.
The highest note averaged 52.53%.

**Orchestral scores.** On 21 movements with human melody annotations, the additional
trees raised mean F1 from 76.70% to 79.78% in measures 1–40 and from 64.30% to 71.47%
in measures 41–80. These are separate excerpts of the same movements, each scored
with uniform velocity. Seven of the 42 excerpts got worse. On ten symphony movements
from another collection, never used before, 1.2.1 scored 79.62% against 78.79% for
1.2.0; 1.2.2 gives the same answers there.
[Scores by movement](benchmark/orchestra.csv) · [Method](BENCHMARK.md#orchestral-excerpts)

Earlier checks on the original model found a 0.6 point advantage on the music it
learned from. Transposing a piece, shuffling its players or making every note equally
loud changed 1% to 8% of its answers. These checks predate the orchestral trees.

Which files, how the right answers were made, and what these figures cannot show:
[BENCHMARK.md](BENCHMARK.md).

### Limits

- **Pieces of a few bars can go wrong.** Where a bass has notes of uneven length, in a
  piece of two to five bars, it may be taken for the melody. Four tests marked as expected
  failures show it.

- **The five-or-more group mixes different kinds of music.** Track counts alone
  do not identify orchestras.
- With one player it is close to the highest note: in most of those test pieces the top
  line of a piano part was taken as the melody, a convention and not a musician's marking.
- **Orchestral passages remain difficult.** A strong countermelody can win over
  the theme, and a melody below a higher part just after it changes hands is found in
  about four bars of ten. Smaller ensembles use the original carrier.
- **A melody passed along inside a bar is followed less well** than one passed bar by
  bar: with three players or more, one player is taken to carry it for the whole bar.
- The melody's notes keep their lengths, so two of them may overlap.
- Drums (channel 10) are ignored, and the first time signature is used for the whole file.
- It reads MIDI, not recordings.

## What it learned from

The two original stages learned from about 16,000 songs in 18,500 versions.

- [CMU's melody data set](https://www.cs.cmu.edu/~music/data/melody-identification/) of pop
  songs (Z. Jiang and R. B. Dannenberg, SMC 2019; labels CC BY 4.0)
- [POP909](https://github.com/music-x-lab/POP909-Dataset), pop songs arranged for piano
- Folk songs and Bach chorales from the corpus of
  [music21](https://github.com/cuthbertLab/music21)
- Rags and classical piano pieces from the [Mutopia Project](https://www.mutopiaproject.org)
- Art songs, orchestral movements and other public-domain scores, [PDMX](https://github.com/pnlong/PDMX)
  among them
- Band songs from the [Lakh MIDI data set](https://colinraffel.com/projects/lmd/) and from
  karaoke files, where the words or a part's name say who sings
- Other versions of songs whose melody was already known, found on the web and matched to
  it note by note

Much of the music for several players was made by a program from music for one or two:
the melody given to one player or passed between them. Real versions count for more.

The additional trees learned from the first 40 measures of 69 scores in
[Hauptstimme and OpenScore Orchestra](https://github.com/MarkGotham/Hauptstimme/tree/8f67785).
The [training notes](training/README.md#orchestral-trees-in-120) describe the split and credits.

No songs are kept in this repository, only what the model learned. The scripts that
gathered the songs, taught the model and measured it are in [training/](training/README.md).
melodyline was made for [Duet](https://github.com/gilrvrv-design/duet), where a person and
a robot play a song together.

## References

- Z. Jiang and R. B. Dannenberg, "Melody Identification in Standard MIDI Files",
  *Proceedings of the 16th Sound and Music Computing Conference* (SMC 2019).
  [Paper](https://www.cs.cmu.edu/~rbd/papers/melody-identification-midi-smc2019.pdf),
  [data](https://www.cs.cmu.edu/~music/data/melody-identification/). melodyline uses its
  idea in the step "who carries it" (`melodyline/carrier.py`): one player carries the
  melody in each bar, and a change of player costs. The paper chooses whole bars of one
  player; melodyline still chooses note by note, and only makes the carrier's notes
  likelier. It also learned from the paper's labelled songs.

## Working on it

```
pip install -e ".[dev]"
pytest
ruff check . && ruff format --check .
```

To make the model better: [training/README.md](training/README.md) is the whole recipe,
from the songs to the trees, with the practice sets and the exams;
[training/TRIED.md](training/TRIED.md) says what was tried and did not work, and what is
still weak; [BENCHMARK.md](BENCHMARK.md) says how it is measured.

## Licence

[MIT](LICENSE), for the code and the trained model. The songs it learned from are not
included and keep their own terms.
