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

## Verification through 1.3.0

We scored 1.1.0 (`15946c9`), 1.2.0 (`facf4cf`) and 1.2.1 on the same 278 files in
[versions.csv](benchmark/versions.csv). The reference melodies were rebuilt with
[the exam scripts](training/README.md#exams) using the archived files in
[melodyline-songs](https://github.com/gilrvrv-design/melodyline-songs/tree/b05fe67a5da957e9cdc20b485748d4397c4feb66/files).
The first exam used `pieces.known`, the second used `src.piece`, and the band songs
used the singer parts identified by `prepb.one`. The table shows mean file F1,
rounded only after averaging.

| Group | Files | 1.1.0 | 1.2.0 | 1.2.1 | 1.3.0 | Highest note |
|---|---:|---:|---:|---:|---:|---:|
| 1 player | 29 | 92.71% | 92.71% | 92.71% | 92.71% | 91.04% |
| 2 players | 18 | 95.40% | 95.40% | 95.40% | 95.62% | 87.73% |
| 3 or 4 players | 23 | 93.33% | 93.33% | 93.33% | 93.33% | 67.69% |
| 5 or more players | 87 | 86.22% | 86.41% | 86.51% | 86.51% | 56.68% |
| Band songs | 121 | 94.01% | 94.01% | 93.97% | 94.01% | 52.53% |

In 1.2.0, three files improved, one declined and 274 kept the same score. From
1.2.0 to 1.2.1, one file improved (an 18-part "In the Hall of the Mountain King",
66.6% to 75.8%), one band song of 15 parts declined (99.6% to 94.6%) and 276 kept
the same score. The generated 12-part example is a separate development test.

For 1.3.0 we used the same 278 files from the
[archived songs](https://github.com/gilrvrv-design/melodyline-songs/tree/460d84dd613408f28a65d46611ace730ade316b2/files)
with the original reference labels, scoring windows and per-file mean. The 1.2.1
group scores reproduced to the displayed precision. Six files improved, one declined
and 271 kept the same score. The overall mean changed from 91.54% to 91.58%.
`versions.csv` holds the 1.3.0 scores.

In the group of 87, the first trees alone scored 76.52%. The second pass brought
that to 83.87%, and adding the original carrier raised it to 86.22%. The carrier
helped 36 files, hurt 10 and left 41 scores unchanged. We kept it and added a
separate set of trees for pieces where the likely lead changes often.

The extra trees run when at least 12 parts play, at least half the notes share an
onset and pitch class with another note, and fewer than 10% of onset slots have a
second-pass probability above 0.8. Their log odds get 75% of the weight and the
original carrier's result gets 25%. Eight of the 278 files meet these criteria.
In 1.2.0 the lead also had to change enough that no part led more than two thirds
of the occupied bars. Six files met all four conditions. In 1.3.0, if one part exceeds
that share, the model checks the arrangement and the lead separately. If both
classifiers favor a band with a singer, the original carrier remains in use.
This changed one band file compared with 1.2.1. The other seven eligible files
kept orchestral scoring. The band improvement is a regression check on a known
case. It does not establish that the change generalizes to other bands.

## Duet checks in 1.3.0

The first and second note models in 1.1.0 and 1.2.1 are identical. The carrier
returns its input unchanged for two players. Enabling it and bypassing it gave
the same answer for every combination below. All counts have zero extras
except where indicated. The last column scores bars 1–8 of the full piece.

| First pass | Second pass | Twinkle 14 | 28 | 56 | Ode excerpt | Ode full |
|---|---|---:|---:|---:|---:|---:|
| Melodyline | Melodyline | 10 | 16 | 29 | 30 | 29 |
| Melodyline | Duet | 14 | 21 | 55 | 30 | 30 |
| Duet | Melodyline | 14 | 28 | 56 | 30 | 29 |
| Duet | Duet | 14 | 26 | 53 | 30 + 1 extra | 30 |
| 1.3.0 | combined | 14 | 28 | 56 | 30 | 30 |

The earlier first pass recovers the repeated low line. The second pass
determines whether the eighth-note D survives when the full song provides context.
The two-player supplement uses both estimates and learns from other tunes.
The line search stayed the same. [Training details](training/duets/README.md).

Each row is mean file F1 in percent. The first four rows and the 262-case
subset belong to the 494-case row. Do not average these rows together.

| Material | Cases | Duet bundled | 1.2.1 | 1.3.0 |
|---|---:|---:|---:|---:|
| Hub | 11 | 95.32 | 94.79 | 95.48 |
| Solo and piano, fixed lead | 100 | 91.26 | 99.36 | 99.41 |
| Same source scores, passing lead | 100 | 92.21 | 97.67 | 97.94 |
| Karaoke pairs, passing lead | 62 | 92.94 | 94.31 | 94.76 |
| Previous three groups combined | 262 | 92.02 | 97.52 | 97.75 |
| All active two-player practice cases | 494 | 92.21 | 95.31 | 95.48 |
| Earlier audit | 168 | 91.06 | 93.94 | 93.07 |
| OpenScore Lieder | 147 | 92.30 | 97.98 | 97.80 |
| Generated Irish arrangements | 214 | 99.80 | 99.61 | 99.62 |
| Extra passing arrangements after freeze | 70 | 90.43 | 90.36 | 91.56 |

Duet used its bundled trees at `86d6a474a48221b389bad05c36e020bdf8f3a133`.
The Hub improved on three songs relative to Duet, declined on Für Elise and tied
on seven. Excluding both requested tunes, the remaining nine averaged 94.65%
against Duet’s 94.56%. On the full eleven, the mean difference was +0.15 points
with an approximate 95% paired bootstrap interval of −0.98 to +1.17.
The Hub reference is approximate. Such a small set cannot establish superiority.

The 262-case subset improved on 70, declined on 21 and tied on 171 against 1.2.1.
Resampling the 162 source groups together gives a 95% interval of +0.12 to +0.37
points for the change. The [full two-player comparison](benchmark/duets.csv) uses 494 active pairs. The earlier count of 495 includes one shared keyboard layout with a single
nonempty player. Keeping it yields 92.22%, 95.31% and 95.48%, respectively.
We also reran the full 694-case reconstruction including the non-duet layouts.
The precise older 713-song list was unavailable.

The 168-case audit includes 141 simulated compact arrangements, 23 solo and
piano examples and four pop excerpts. Compact arrangements scored 92.33% against
93.42% for 1.2.1. The Lieder check used the vocal staff as a proxy. Its small decline
against 1.2.1 is also real in this sample. Irish examples were arranged by program
from the music21 O’Neill collection. In the final 70 cases a program reassigned the
vocal line and accompaniment of additional PDMX scores every two, four or eight
bars. Only sources from the unused end of the archive were considered.
Against Duet the gain was +1.13 points with a 95% interval of −0.11 to +2.44.

Practice scores use onset and pitch class on the original eight-slots-per-beat
grid, retaining each set’s original scoring mask. Audit and additional examples
use 24 slots per beat and count every returned note key. Confidence intervals use
10,000 paired resamples. The 72-case sensitivity check measured the size of the
symmetric difference divided by the combined size of both predicted note sets.
Swapping the part labels changed 0.006% on average and a five-semitone
transposition changed 0.38%. For 1.2.1 these were 0% and 0.20%. No invariance is
guaranteed. These tests assess the selection of notes, independently of F1.

We inspected benchmark results during development, discarded candidates that
regressed and screened the actual training excerpts for shared melody fragments.
The final refit excluded six training and two development excerpts. Its settings
were fixed before repeating the measurements. The 70 extra cases were set up
after the final fit. Related source music may exist in older training collections.

## Independent sets and other systems

300 songs with a singer were drawn at random from the Lakh MIDI data set, under rules fixed
before scoring. On them 1.3.0 scores 87.51%, a simple part picker trained on the same
practice files 89.91%, and the highest note 51.79%. The
[file lists, all scores and the method](benchmark/independent/README.md) also cover two
published neural networks, 130 hymn files and the 278 files above.

## Where a part sits above the melody

A check made after the independent sets, on 42 written scores for four to twelve players
of 30 well-known tunes from PDMX, none in any training or test list. The melody was keyed
by program from a single-line score of each tune, and each piece was grouped from its key
alone. 1.3.0 was scored once, with the rule of the first two sets.

| Where the melody sits | Pieces | 1.3.0 | Highest note | Under 50% |
|---|---:|---:|---:|---:|
| On top, alone | 4 | 98.7% | 95.8% | 0 |
| Mixed | 14 | 94.6% | 86.0% | 0 |
| Doubled by another player | 10 | 84.9% | 77.0% | 1 |
| A part above it (top in under 70% of its notes) | 14 | 64.6% | 58.8% | 5 |

With a part above the melody, 1.3.0 is little better than the highest note: it follows a
saxophone over a tenor tune, or the soprano where the tenor has the tune. Doubling alone
costs little; the one piece under 50% there has a key that looks wrong, and the group
averages 94.0% without it. The set is small, its first group has four pieces, and only the
worst keys were looked at. Three of its tunes are also among the hymn tunes of the
independent sets. The scoring rule was changed after a first scoring that gave nothing for
following a doubling; the [rules, the pieces and both scorings](training/checks/above/README.md)
are kept.

## What the scores can and cannot show

- **The answers are a program's.** Where the matching program marks a wrong note, both the
  model and the baseline are judged against it.
- **With one player, the answer is partly a convention.** A piano version's melody is
  matched note by note, but where it is doubled or decorated the choice is the program's.
- **The sets were used more than once.** The first set and the band songs were scored four
  times and the second set three times while the model was chosen. The same files were used
  to refine when the orchestral trees run. A broader rule
  hurt band songs. All three sets were scored once more for 1.2.1, after its rule was
  fixed. The final figures may therefore be optimistic.
- **They are not a sample of all music.** The pieces are short, tonal and well known; long
  orchestral movements are few.
- **The files are stored separately.** Use the archive above with the
  [exam scripts](training/README.md#exams). A new web search can return different files.

## Orchestral excerpts

These are human-annotated movements from [Hauptstimme and OpenScore
Orchestra](https://github.com/MarkGotham/Hauptstimme/tree/8f67785). The 21 movements
were excluded from fitting the additional trees by work. Each window is passed to
`find_melody` on its own. The two rows cover the same movements.

| Measures | Movements | 1.1.0 | 1.2.0 | 1.2.1 | Improved | Unchanged | Declined |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1–40 | 21 | 76.70% | 77.92% | 79.78% | 8 | 8 | 5 |
| 41–80 | 21 | 64.30% | 70.47% | 71.47% | 12 | 7 | 2 |

In the 1.3.0 rerun, all 42 scores matched 1.2.1. The original note probabilities
were cached and the carrier, orchestral decision and line search were rerun.

The last three columns compare 1.2.1 with 1.1.0. Against 1.2.0, 1.2.1 improved
eight excerpts, left 31 unchanged and lowered three.

Each movement has equal weight. Each excerpt uses pitch class at a rounded onset
on a grid of 24 positions per normalized beat. Multiple instruments doubling the
same note count once. The score ignores octave and instrument identity. Uniform
velocity removes expressive dynamics. The [training script](training/fit/orchestra.py)
filters for alignment and applies the same criteria to both versions.
See [all 42 scores](benchmark/orchestra.csv) and [reproduction steps](training/README.md#orchestral-trees-in-120).

The opening scores were inspected during development. The later excerpts were
scored after the selection rule was fixed. They offer a check on different passages
in familiar works. By 1.2.1 these 21 movements had been examined many times, in an
analysis of where the errors come from, so its change was chosen on the 69 training
movements alone (measures 41–80: 69.05% to 71.16%) and then confirmed on other music.

**Other methods on the same excerpts.** The part picker of the
[independent sets](benchmark/independent/README.md) and the highest note were scored on the
same 42 excerpts with the same rule ([orchestra_others.csv](benchmark/orchestra_others.csv),
[the script](benchmark/independent/scripts/orchestra_others.py)).

| Measures | 1.3.0 | Part picker, all notes | Part picker, top notes | Highest note |
|---|---:|---:|---:|---:|
| 1–40 | 79.78 | 66.32 | 66.65 | 73.43 |
| 41–80 | 71.47 | 58.03 | 58.09 | 67.02 |

1.3.0 leads the part picker with top notes by 13.1 points (95% interval, resampling the 7
works: 5.9 to 19.3) and 13.4 points (10.6 to 17.1). Its lead over the highest note, 6.4
points (−1.4 to 11.2) and 4.5 points (−3.2 to 10.3), is not certain: in Bach's fourth
Brandenburg Concerto the highest note is ahead in 5 of 6 excerpts. These movements were
examined during development, so the leads may be optimistic. The part picker was retrained
for this check; its by-bar scores on the other sets differ from the published ones by up to
1.5 points. The script's own intervals resample movements, not works.

### A second collection

The [MCTL Symphony Dataset](https://github.com/kyuchia/mctl-symphony-dataset) marks
each instrument's role over time in whole symphonies. Ten movements were set aside
before 1.2.1's change was tried and scored once: Mozart's Symphony No. 41 (four),
Dvořák's No. 9 (four) and Tchaikovsky's No. 6 (the second and fourth). Every window
of 40 measures is scored as above, a note counting as melody where its instrument's
role contains "mel".

| Movements | 1.2.0 | 1.2.1 | Improved | Unchanged | Declined |
|---:|---:|---:|---:|---:|---:|
| 10 | 78.79% | 79.62% | 6 | 4 | 0 |

The mean gain is 0.83 points (95% range by resampling movements: 0.23 to 1.59).
Several instruments are often marked at once, which lowers recall for every version.
Whether the first trees met these symphonies in another form during training was not
checked. The reader written for this collection is not in the repository. These results cannot establish performance on other orchestras.

With three players or more, 1.3.0 runs the code of 1.2.2, which gave 1.2.1's answer in
every one of these windows when scored with the same reader. A separate
reconstruction of that reader, made for 1.3.0 without it, used 91 windows and gave
64.98% for 1.2.0 and 66.13% for 1.2.1 and 1.3.0 alike.

## Short simple pieces

The sets above are full-length files, mostly for bands and many parts. A model that led
on all of them failed five of twenty simple checks in the Duet application (a bass
note before a line alone, a tune answered low, Ode to Joy passed to a second player),
so a set of short pieces was built afterwards and scored once.

It holds 225 pieces of 157 tunes for one or two players: 209 written scores from PDMX
and 16 MIDI files from bitmidi.com, at most 64 bars and 600 notes each (a typical
piece has 18 bars), nothing made, arranged or cut by program. The melody is a
single-line score of the tune, believed where a hand-written opening or a second
single-line score agrees, and matched onto each piece as in the first sets (fit 0.88
or more; 16 very short pieces by laying the whole line over them, fit 0.95 or more).
Of 544 tunes with a believed melody, 142 were left out as like material some model
learned from: the 17,892 practice and exam songs, the folk tunes behind the folk
practice, the sung lines of the vocal scores behind 1.3.0's duet trees, the Hub's
songs. The list and the rules were fixed before any model ran. The score is the
practice sets': pitch class at an onset, eight positions a beat.

| | Pieces | Duet's bundled model | 1.2.2 | 1.3.0 | Highest note |
|---|---:|---:|---:|---:|---:|
| All | 225 | 91.5 | 91.4 | 91.8 | 91.1 |
| 1 player | 19 | 97.5 | 97.5 | 97.5 | 94.9 |
| 2 players | 206 | 90.9 | 90.8 | 91.3 | 90.8 |
| Melody on top | 210 | 93.4 | 92.6 | 93.5 | 93.4 |
| Melody below the other part | 11 | 68.2 | 76.9 | 67.6 | 49.4 |
| Melody passes between players | 4 | 55.3 | 64.5 | 70.7 | 86.3 |
| Pieces under 80% | 225 | 22 | 22 | 23 | 25 |

No pair of models differs beyond chance: 1.3.0 against Duet's +0.3 points (95% range
by resampling tunes: −1.2 to +1.9), against 1.2.2 +0.5 (−0.4 to +1.5). Each fails on
different pieces. On Duet's twenty checks its bundled model and 1.3.0 pass all, 1.2.2
fifteen.

What it cannot show: with the melody on top in 210 pieces, the two harder rows are
rough. Most well-known children's songs were among the learned material and are
absent; the set is 111 dance tunes with a bass, 81 hymns and carols and 33 folk,
children's and national songs. Hymn versions often share one setting. Of 24 keys read
by eye all were the right tune and six had one to three notes wrong. The tunes are
split in two halves (120 and 105 pieces) for later work; both were scored here, once.
The pieces are not in the repository.

## Earlier checks

- On music it learned from, the model scores 0.6 points more, on average over 32 kinds of
  music, than on unseen music of the same kind.
- Transposing a piece changes 3.5% of its answers, making every note equally loud 7.6%,
  shuffling the players 1.0%, playing it backwards 1.2%.
