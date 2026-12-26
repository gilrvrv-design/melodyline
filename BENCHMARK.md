# How melodyline was measured

The MIDI benchmark uses three sets gathered from the web for earlier releases.
A [separate orchestral check](#orchestral-excerpts) uses annotated scores.
Each MIDI file is listed in
[benchmark/versions.csv](benchmark/versions.csv) with its own score. The MIDI files are
other people's work and are not in this repository.

## The three sets

| Set | Files scored | What it is |
|---|---|---|
| First set of well-known pieces | 75 versions of 19 pieces | Carols, folk songs, marches and classical pieces everyone knows |
| Second set of well-known pieces | 82 versions of 32 pieces | The same kind, other pieces |
| Band songs | 121 songs | Songs for a band with a singer |

The versions came from searches for each piece's name on bitmidi.com, midis101.com,
midiworld.com and mfiles.co.uk; the band songs from bitmidi.com.

## How the right answer was made

No person marked the melody in these files. It was found in two ways, both by program.

**Well-known pieces: one melody, matched to every version.** The melody of each piece is
known once: written out by hand from the score, or taken from one part of a Mutopia
Project file. A program then looks for that melody in each version found on the web: the
same notes in the same order, in any key, at any speed and octave, whoever plays them. The
notes it finds are the right answer for that version. Notes in bars where the melody was
not found count for nothing, neither right nor wrong.

**Band songs: the karaoke trick.** Many MIDI files of songs carry the words, each syllable
timed to a note. The part whose notes fall on the syllables is the singer's, and its notes
are the right answer (51 songs). Where a file has no words, a part named as the melody or
the voice is taken (70 songs).

## What was left out

- A search for a piece's name also brings other songs with a like name. A version where the
  known melody was not found, or fitted poorly, was left out: 702 of the 859 files found for
  the two sets of pieces, most of them other songs.
- A band song was left out if its melody was already among the songs learned from, if it
  was a second copy, or if a harmony part moved with the singer.
- Any song whose melody matched one of the 17,892 songs used in training, by a fingerprint
  of its melody's steps, was left out of all three sets.

Leaving out versions that could not be matched may favour the versions that are easier to
read. It was decided by the matching program alone, before any model was scored.

## The score

Each file gets an F1 score over its melody notes. Missed notes and extra notes both
lower the score. Each file has equal weight in the mean for its group. The same scoring
rule applies to the highest note at each onset.

For the well-known pieces, the scorer matches pitch classes within 0.13 quarter notes
of the reference onset. For the band songs, it compares pitch classes on a grid of eight
positions per beat in bars where the singer sings.

## Verification for 1.2.0

We scored 1.1.0 (`15946c9`) and 1.2.0 on the same 278 files in
[versions.csv](benchmark/versions.csv). The reference melodies were rebuilt with
[the exam scripts](training/README.md#exams) using the archived files in
[melodyline-songs](https://github.com/gilrvrv-design/melodyline-songs/tree/b05fe67a5da957e9cdc20b485748d4397c4feb66/files).
The first exam used `pieces.known`, the second used `src.piece`, and the band songs
used the singer parts identified by `prepb.one`. The table shows mean file F1,
rounded only after averaging.

| Group | Files | 1.1.0 | 1.2.0 | Highest note |
|---|---:|---:|---:|---:|
| 1 player | 29 | 92.71% | 92.71% | 91.04% |
| 2 players | 18 | 95.40% | 95.40% | 87.73% |
| 3 or 4 players | 23 | 93.33% | 93.33% | 67.69% |
| 5 or more players | 87 | 86.22% | 86.41% | 56.68% |
| Band songs | 121 | 94.01% | 94.01% | 52.53% |

In 1.2.0, three files improved, one declined and 274 kept the same score. The
generated 12-part example is a separate development test.

In the group of 87, the first trees alone scored 76.52%. The second pass brought
that to 83.87%, and adding the original carrier raised it to 86.22%. The carrier
helped 36 files, hurt 10 and left 41 scores unchanged. We kept it and added a
separate set of trees for pieces where the likely lead changes often.

The extra trees run when at least 12 parts play, no one part leads more than
two thirds of the occupied bars, at least half the notes share an onset and pitch
class with another note, and fewer than 10% of onset slots have a second-pass
probability above 0.8. Their log odds get 75% of the weight and the original
carrier's result gets 25%. Six of the 278 files met these criteria.

## What the scores can and cannot show

- **The answers are a program's.** Where the matching program marks a wrong note, both the
  model and the baseline are judged against it.
- **With one player, the answer is partly a convention.** A piano version's melody is
  matched note by note, but where it is doubled or decorated the choice is the program's.
- **The sets were used more than once.** The first set and the band songs were scored four
  times and the second set three times while the model was chosen. The same files were used
  to refine when the orchestral trees run. A broader rule
  hurt band songs. The final figures may therefore be optimistic.
- **They are not a sample of all music.** The pieces are short, tonal and well known; long
  orchestral movements are few.
- **The files are stored separately.** Use the archive above with the
  [exam scripts](training/README.md#exams). A new web search can return different files.

## Orchestral excerpts

These are human-annotated movements from [Hauptstimme and OpenScore
Orchestra](https://github.com/MarkGotham/Hauptstimme/tree/8f67785). The 21 movements
were excluded from fitting the additional trees by work. Each window is passed to
`find_melody` on its own. The two rows cover the same movements.

| Measures | Movements | 1.1.0 | 1.2.0 | Improved | Unchanged | Declined |
|---|---:|---:|---:|---:|---:|---:|
| 1–40 | 21 | 76.70% | 77.92% | 4 | 14 | 3 |
| 41–80 | 21 | 64.30% | 70.47% | 8 | 12 | 1 |

Each movement has equal weight. Each excerpt uses pitch class at a rounded onset
on a grid of 24 positions per normalized beat. Multiple instruments doubling the
same note count once. The score ignores octave and instrument identity. Uniform
velocity removes expressive dynamics. The [training script](training/fit/orchestra.py)
filters for alignment and applies the same criteria to both versions.
See [all 42 scores](benchmark/orchestra.csv) and [reproduction steps](training/README.md#orchestral-trees-in-120).

The opening scores were inspected during development. The later excerpts were
scored after the selection rule was fixed. They offer a check on different passages
in familiar works. These results cannot establish performance on whole movements
or on other orchestras.

## Earlier checks

- On music it learned from, the model scores 0.6 points more, on average over 32 kinds of
  music, than on unseen music of the same kind.
- Transposing a piece changes 3.5% of its answers, making every note equally loud 7.6%,
  shuffling the players 1.0%, playing it backwards 1.2%.
