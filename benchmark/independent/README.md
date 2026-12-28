# Independent test sets and other systems

Two test sets for melodyline 1.3.0 that anyone can rebuild from the
[Lakh MIDI data set](https://colinraffel.com/projects/lmd/), and the scores of other systems
on them and on the 278 files of [versions.csv](../versions.csv). All figures are mean file
F1 in percent. The MIDI files are other people's work and are not here. The lists of the
test sets and their answers are in [melodyline-songs](https://github.com/gilrvrv-design/melodyline-songs/tree/05a592f1aea7a917ff0d393263fe01f4dce795cf/tests); they name each file by its MD5
sum, which is its file name in `lmd_full`.

**Please keep these files out of training and tuning.** They only work as a test while no
model has learned from them. If one is used to choose a model, say so next to the score.

## Random songs

300 songs with a singer and at least three players. All files of `lmd_full.tar.gz` (MD5
`2536ce3fd2cede53ddaa264f731859ab`) were put in a random order with the seed 20261227 and
visited in that order. A file was kept if its lyrics (123) or exactly one track name (177)
show which part sings, and its melody is unlike 19,013 melodies from training and earlier
tests. The first 300 came from 7,629 files. The [rules](random_rules.md) were fixed before
any system was scored, and each system was scored once. The scoring is that of the band
songs in [BENCHMARK.md](../../BENCHMARK.md#the-score).

| Songs | Files | melodyline 1.3.0 | Part picker, all notes | Part picker, top notes | melodyline, players merged | CNN | LStoM | Highest note |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 or 4 players | 74 | 91.99 | 95.60 | 93.93 | 74.81 | 77.98 | 64.30 | 68.32 |
| 5 to 8 players | 141 | 86.98 | 87.90 | 86.07 | 58.91 | 49.59 | 48.92 | 50.29 |
| 9 or more players | 85 | 84.49 | 88.28 | 86.82 | 47.78 | 38.51 | 39.47 | 39.86 |
| All | 300 | 87.51 | 89.91 | 88.22 | 59.68 | 53.46 | 50.04 | 51.79 |
| Singer known by lyrics | 123 | 94.60 | 94.51 | 94.13 | 59.17 | 45.38 | 47.38 | 48.72 |
| Singer known by track name | 177 | 82.59 | 86.71 | 84.11 | 60.03 | 59.06 | 51.89 | 53.92 |

The part picker with all notes is 2.40 points ahead of melodyline (95% interval 0.43 to
4.41). Its lead comes from the songs labelled by a track name. With top notes only, the two
are level.

## The 278 files of the benchmark

| Group | Files | melodyline 1.3.0 | Part picker, all notes | Part picker, top notes | melodyline, players merged | CNN | LStoM | Highest note |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 player | 29 | 92.70 | 91.04 | 91.04 | 92.71 | 83.02 | 81.29 | 91.04 |
| 2 players | 18 | 95.62 | 81.58 | 95.15 | 94.49 | 85.50 | 79.31 | 87.73 |
| 3 or 4 players | 23 | 93.33 | 76.28 | 83.25 | 78.93 | 75.21 | 61.44 | 67.69 |
| 5 or more players | 87 | 86.51 | 78.45 | 80.09 | 66.35 | 64.41 | 50.81 | 56.68 |
| Band songs | 121 | 94.01 | 95.19 | 93.81 | 64.66 | 50.86 | 50.09 | 52.53 |
| All | 278 | 91.58 | 87.07 | 88.44 | 71.23 | 62.71 | 56.40 | 61.38 |

`versions.csv` rounds to one decimal, so `table.py` prints 67.70 where the unrounded mean is
67.69.

## Hymn tunes

130 Lakh files of 19 hymn tunes, found by matching each tune. melodyline scores 92.24, the
part picker 92.80 with top notes and 85.03 with all notes, the CNN 88.91, the highest note
88.36 and LStoM 73.18. On the 39 files with five or more players melodyline scores 79.98,
behind the part picker with top notes (82.79) and the CNN (81.88). The "Holy, Holy, Holy"
files were looked at after scoring.

## Pop piano (POP909)

On 61 of the 86 published test songs, with all notes in one part, the best LStoM scores
73.43, melodyline 62.04, the best CNN 55.39 and the highest note 51.47. The other 25 songs
were left out because melodyline had used them.

## Classical themes, more sets for the networks, the labels

Added later, [on their own page](classical/README.md): 516 Lakh files in which a classical
theme was found (melodyline 83.08, the part picker by bar with top notes 83.54, the highest
note 77.85; with one player 86.68 against the highest note's 93.04), the two networks on the
CMU songs and the orchestral sets, and a check that words and track names point to the same
part (95.7% of 671 songs).

## The systems

- **Part picker** ([partsys.py](scripts/partsys.py), [rules](picker_rules.md)): boosted
  trees that name the likeliest player from register, density, note lengths and motion.
  Trained on melodyline's own practice files. In the score files `song` picks one player for
  the whole song and `bar` one for each bar; `all` keeps every note, `top` the highest at
  each onset. The tables show `bar`.
- **melodyline, players merged**: melodyline 1.3.0 given the same notes as one player.
- **CNN**: Simonetta et al. 2019, with its published weights. It sees no players. `mozart`
  and `pop` are its two models, `mono` its single-line output. The tables of the first two
  sets show `mozart_mono`, the best on the 278 files.
- **LStoM**: Kosta et al. 2022, published without weights, so retrained once on the published
  POP909 split. It sees no players. `released` or `bidirectional` is the network, `file` or
  `pitch` the order of tied notes, and `mono` keeps the likeliest note at each onset. The
  tables of the first two sets show `released_pitch_mono`, the best on the 278 files.

Both networks were made for piano or solo music, so files for many players lie outside
their intended use.

## What these scores cannot show

- The answers are a program's. Nobody has checked the labels of the random songs or the
  hymns by ear.
- The random songs were found with the rules that also labelled much of the training set,
  and some songs used only as practice tests may not have been excluded.
- The part picker was made for this comparison and is not a published system.

## Files

| File | What it holds |
|---|---|
| [`random/songs.csv`, `hymns/files.csv`](https://github.com/gilrvrv-design/melodyline-songs/tree/05a592f1aea7a917ff0d393263fe01f4dce795cf/tests) in melodyline-songs | The test sets: MD5 sum, players and, for the random songs, the track and channel that sing |
| `random_scores.csv`, `versions_scores.csv`, `hymn_scores.csv`, `pop909_scores.csv` | F1 of every system and variant on each file |
| `table.py` | Prints the first three sets' figures and intervals: `python table.py` |
| `scripts/` | The scripts as they were run, kept as a record. They expect the archives and the [exam files](../../training/README.md#exams) in one working folder. The network ports are not included. |
